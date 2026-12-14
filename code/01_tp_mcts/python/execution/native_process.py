"""C++ 프로세스와 통신하고 leaf 평가 요청을 처리한다."""
import json
import os
from pathlib import Path
import resource
import selectors
import subprocess
import time

from ..model_input.pddl_adapter import InputError, UnsupportedModel
from .native_binary import online_binary


class DecisionTimeout(TimeoutError):
    pass


class EpisodeTimeout(TimeoutError):
    pass


def scalar_leaf_reply(costs):
    """구형 프로토콜에 구성 요소별 비용을 합친 raw cost를 반환한다."""
    if any(cost is None for cost in costs):
        return ['PDDL_H', 'dead_end']
    if len(costs) == 1:
        return ['PDDL_H', str(costs[0])]
    first, second = costs
    return ['PDDL_H', str(first + second + first * second)]


class NativeOnline:
    def __init__(self, model, seed=0, memory_gb=12, cpu_cores=2,
                 server='--online-server', protocol='TPMCTS_ONLINE1', trace_path=None, trace_mode='full'):
        self.binary = online_binary()
        self.buffer = b''
        self.selector = selectors.DefaultSelector()
        self.stderr = None
        self.process = None
        self.cpu_ids = sorted(os.sched_getaffinity(0))[:cpu_cores]
        def limits():
            os.sched_setaffinity(0, self.cpu_ids)
            resource.setrlimit(resource.RLIMIT_AS, (memory_gb * 1024**3, memory_gb * 1024**3))
            resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        self.limits = limits
        self.pddl_replay = None
        self.paper_leaf = None
        import tempfile
        self.stderr = tempfile.TemporaryFile()
        environment = None
        if trace_path is not None:
            environment = dict(os.environ, TP_MCTS_NATIVE_TRACE=str(Path(trace_path).resolve()),
                               TP_MCTS_NATIVE_TRACE_MODE=trace_mode)
        try:
            self.process = subprocess.Popen([str(self.binary), server], stdin=subprocess.PIPE,
                stdout=subprocess.PIPE, stderr=self.stderr, preexec_fn=limits, env=environment)
            self.selector.register(self.process.stdout, selectors.EVENT_READ)
            hello = self.read(time.monotonic() + 5)
            if hello != {'protocol': protocol, 'abi': 1}:
                raise InputError('Rebuild the native executable: online protocol unavailable')
            payload = model.serialize()
            self.request(f'MODEL {len(payload.encode())}\n' + payload, time.monotonic() + 5)
            if protocol == 'TPMCTS_ONLINE1':
                self.request(f'SEED {seed}\n', time.monotonic() + 5)
        except BaseException:
            self.close()
            raise

    # 프로세스가 JSON 한 줄을 반환할 때까지 기다린다. 남은 시간에는 통신 대기도 포함된다.
    def read(self, deadline):
        while b'\n' not in self.buffer:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not self.selector.select(remaining):
                raise DecisionTimeout('Native online response deadline exceeded')
            data = os.read(self.process.stdout.fileno(), 65536)
            if not data:
                self.stderr.seek(0)
                raise RuntimeError(f'Native executable exited (code {self.process.poll()}): ' + self.stderr.read()[-2000:].decode(errors='replace'))
            self.buffer += data
        line, self.buffer = self.buffer.split(b'\n', 1)
        result = json.loads(line)
        if 'error' in result:
            if result['error'].startswith(('Sapa RTPG input outside the supported paper model:',
                                           'Heuristic requires a finite deadline:')):
                raise UnsupportedModel(result['error'])
            raise RuntimeError(result['error'])
        return result

    def request(self, command, deadline):
        if time.monotonic() >= deadline:
            raise DecisionTimeout('Online decision deadline exceeded before dispatch')
        self.process.stdin.write(command.encode())
        self.process.stdin.flush()
        result = self.read(deadline)
        # C++이 leaf 평가를 요청하면 준비한 평가기를 호출한 뒤 원래 요청의 응답을 계속 읽는다.
        while 'pddl_prefix' in result:
            if self.pddl_replay is None and self.paper_leaf is None:
                raise InputError('Native search requested a reference value without a PDDL replay evaluator')
            try:
                if 'scenario_seed' in result:
                    components = self.paper_leaf.evaluate_components(result, deadline)
                    reply = (['PDDL_COMPONENTS'] if self.paper_leaf.component_reply else
                             scalar_leaf_reply(list(components.values())))
                    for name, value in components.items():
                        reply.extend((name, 'dead_end' if value is None else str(value)))
                else:
                    raw = self.pddl_replay.evaluate(result['pddl_prefix'], deadline, self.limits)
                    reply = ['PDDL_H', 'dead_end' if raw is None else str(raw)]
            except TimeoutError as exc:
                raise DecisionTimeout(str(exc)) from exc
            self.process.stdin.write((' '.join(reply) + '\n').encode())
            self.process.stdin.flush()
            result = self.read(deadline)
        if command == 'EVALUATE\n' and self.paper_leaf:
            result.update(self.paper_leaf.last)
        return result

    def close(self):
        if self.process is not None:
            try:
                self.process.stdin.close()
                self.process.wait(timeout=.2)
            except (OSError, subprocess.TimeoutExpired):
                self.process.kill()
                self.process.wait(timeout=2)
            self.process.stdout.close()
            self.process = None
        self.selector.close()
        if self.stderr is not None:
            self.stderr.close()

    def __enter__(self):
        return self

    def __exit__(self, *unused):
        self.close()
