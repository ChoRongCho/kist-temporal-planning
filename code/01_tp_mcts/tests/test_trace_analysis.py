"""Analysis must distinguish committed end times from virtual lower bounds."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'code/tools'))
from analyze_tp_mcts_trace import analyze


class TraceAnalysisTests(unittest.TestCase):
    def fixture(self,folder):
        symbols={'snap_meta':[
            dict(id=0,stage='start',pair=1,calendar=True,duration=5,action='window',arguments=[]),
            dict(id=1,stage='end',pair=0,calendar=True,duration=5,action='window',arguments=[])]}
        (folder/'native_symbols.json').write_text(json.dumps(symbols))
        rows=[]
        def add(event,**kw):
            rows.append(dict(seq=len(rows),event=event,decision=0,iteration=0,evaluation=0,**kw))
        fixed=dict(action=1,start_event=2,end_event=3)
        add('session_ready',stn=dict(pending=[fixed]))
        add('decision_begin',stn=dict(pending=[fixed]))
        add('node_begin',node=1)
        add('node_begin',node=2)
        add('outcome_branch',node=1,action=0,child=2)
        for pending,time,value in [(fixed,6,.5),
                                   (dict(action=1,start_event=20,end_event=30),6,.5),
                                   (fixed,7,0)]:
            add('heuristic_request',node=2,context='leaf')
            add('ptrpg_begin',pending_stn=dict(pending=[pending]))
            add('ptrpg_apply',action=1,phase='first',time=time)
            add('ptrpg_end',value=value)
        add('decision_end',chosen=-1,iterations=3,candidates=[])
        (folder/'native_trace.jsonl').write_text('\n'.join(json.dumps(r) for r in rows)+'\n')
        return rows

    def test_only_same_committed_event_can_overrun_its_fixed_end(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);self.fixture(folder)
            with contextlib.redirect_stdout(io.StringIO()):result=analyze(folder)
            self.assertEqual(result['ptrpg_fixed_end_overruns'],2)
            self.assertEqual(result['positive_fixed_end_overruns'],1)
            self.assertEqual(result['positive_dead_end_evaluations'],2)
            records=[json.loads(x) for x in (folder/'trace_analysis/temporal_overruns.jsonl').read_text().splitlines()]
            self.assertEqual([r['relaxed_end'] for r in records],[6,7])

    def test_sequence_gap_is_not_silently_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder=Path(tmp);rows=self.fixture(folder);rows[1]['seq']+=1
            (folder/'native_trace.jsonl').write_text('\n'.join(json.dumps(r) for r in rows)+'\n')
            with self.assertRaisesRegex(ValueError,'sequence gap'):analyze(folder)


if __name__=='__main__':unittest.main()
