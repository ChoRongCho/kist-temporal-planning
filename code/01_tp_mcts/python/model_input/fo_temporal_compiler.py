"""결정론적 PDDL에서 시작·종료 endpoint의 간섭 조건을 컴파일한다.

원본 분리기로 시작·종료를 나눈 뒤, action이 진행 중일 때 다른 endpoint가
그 action의 유지 조건을 깨는지 검사한다. 서로 다른 시각의 반대 효과는 실행할 수 있다.
endpoint의 전제조건은 분리한 action이 검사하고, 의존하는 endpoint의 시간 간격은 STN으로 표현한다.
"""
from collections import defaultdict


def endpoint_converter(base):
    class FOEndpointConverter(base):
        def _mutex_actions(self):
            snaps = {a.name: a for a in self._converted_problem.actions}
            execution = {}
            protected = {True: defaultdict(set), False: defaultdict(set)}
            for action in self._original_problem.actions:
                start = snaps['start_' + action.name]
                running = next(f for f in start.add_effects
                               if f.fluent() == self._inExecution)
                execution[action.name] = running
                for condition in action.preconditions.get('OVERALL', []):
                    protected[condition.value.constant_value()][condition.fluent].add(running)

            for snap in snaps.values():
                # 유지 조건과 반대되는 값을 쓰는 효과가 간섭을 일으킨다.
                # 두 효과가 서로 반대여도 발생 endpoint가 다르면 그것만으로 mutex를 만들지 않는다.
                guards = set()
                for fact in snap.del_effects:
                    guards.update(protected[True].get(fact, ()))
                for fact in snap.add_effects:
                    guards.update(protected[False].get(fact, ()))
                # action의 종료 효과는 자신의 유지 조건을 바꿀 수 있다.
                # 시작 효과가 자신의 유지 조건을 깨는 조합은 FiniteInput에서 제외한다.
                guards.discard(execution[snap.name.split('_', 1)[1]])
                snap._neg_preconditions.update(guards)

    return FOEndpointConverter
