"""Explicit nominal witnesses for YAML input semantics, never a search policy."""
import json
import time
from python.execution.native_process import NativeOnline
from python.validation.yaml_validation import Replay


class NativeWitness:
    def __init__(self,model,seed=0):
        self.model=model;self.native=NativeOnline(model,server='--server',protocol='TPMCTS_PROCESS1')
        self.native.request(f'CONFIG {seed} 10\n',time.monotonic()+5)
        self.snapshot=self.native.request('SNAPSHOT 0\n',time.monotonic()+5)
        self.replay=Replay(model);self.now=0.;self.rows=[]
        self.ends={model.actions[i]['pair']:float(model.actions[i]['duration']) for i in model.initial_starts}
    def close(self):self.native.close()
    def apply(self,aid,at=None):
        at=self.now if at is None else at
        self.native.request(f'APPLY {aid} 1 {at}\n',time.monotonic()+5)
        self.snapshot=self.native.request('SNAPSHOT 0\n',time.monotonic()+5)
        a=self.model.actions[aid];meta=self.model.metadata[aid]
        if a['kind']==1:self.ends[a['pair']]=at+float(a['duration'])
        elif a['kind']==2:self.ends.pop(aid)
        row=dict(time=at,action=meta,state=self.snapshot['state'],terminal=self.snapshot['terminal'])
        self.replay.step(row);self.rows.append(row);self.now=at
    def normalize(self):
        while True:
            automatic=[a for a in self.snapshot['mdp_legal'] if self.model.actions[a]['automatic']]
            if not automatic:return
            self.apply(automatic[0])
    def advance(self,to):
        self.normalize()
        while self.ends and min(self.ends.values())<=to:
            at=min(self.ends.values())
            due=[a for a,t in self.ends.items() if t==at and a in self.snapshot['mdp_legal']]
            if not due:raise AssertionError('Required endpoint is not executable at '+str(at))
            self.apply(due[0],at);self.normalize()
        self.now=to
    def start(self,name):
        self.normalize()
        options=[a for a in self.snapshot['mdp_legal'] if self.model.metadata[a].get('action')==name
                 and self.model.metadata[a]['stage'] in ('start','instant') and self.model.metadata[a]['kind']=='physical']
        if len(options)!=1:raise AssertionError(('No unique applicable physical start',name,options))
        aid=options[0];self.apply(aid);self.normalize()
        return float(self.model.data['grounded'][self.model.metadata[aid]['source']]['duration'])
    def perform(self,name):
        duration=self.start(name);self.advance(self.now+duration)
        return self.snapshot
