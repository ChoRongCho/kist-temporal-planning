"""C++ endpoint 실행 기록을 원본 YAML 모델에서 재생해 상태와 목표를 확인한다.

fact와 수치 값, 시작·종료 시각, 실패 복원, 자동 시작, 재사용 대기 시간과 고정 시각 event를 검사한다.
"""
from copy import deepcopy
from fractions import Fraction
import json
from ..model_input.yaml_grounding import atom


class Replay:
    def __init__(self,model):
        self.model=model
        self.d=model.data
        self.facts=set(self.d['public'])
        self.numbers=dict(self.d['numeric'])
        self.pending={}
        self.scheduled=[]
        self.now=Fraction(0)
        self.events=0
        self.calendar={t:list(es) for t,es in self._calendar().items()}

    def _calendar(self):
        result={}
        for t,e in self.d['tils']:
            result.setdefault(t,[]).append(e)
        for _,t,_ in self.d['deadlines']:
            result.setdefault(t,[])
        return result

    def number(self,e,numbers=None):
        numbers=self.numbers if numbers is None else numbers
        if not isinstance(e,list):
            return Fraction(str(e))
        if e[0]=='+':
            return sum(self.number(x,numbers) for x in e[1:])
        if e[0]=='-':
            return self.number(e[1],numbers)-self.number(e[2],numbers)
        return numbers[atom(e)]

    def holds(self,e,facts=None,numbers=None):
        facts=self.facts if facts is None else facts
        if e[0]=='not':
            return not self.holds(e[1],facts,numbers)
        if e[0]=='and':
            return all(self.holds(x,facts,numbers) for x in e[1:])
        if e[0] in ('=','<','<=','>','>='):
            l,r=self.number(e[1],numbers),self.number(e[2],numbers)
            return {'=':l==r,'<':l<r,'<=':l<=r,'>':l>r,'>=':l>=r}[e[0]]
        return atom(e) in facts

    def apply(self,es,facts,numbers):
        old_facts=set(facts)
        old_numbers=dict(numbers)
        def one(e):
            if e[0]=='when':
                if self.holds(e[1],old_facts,old_numbers):
                    one(e[2])
            elif e[0]=='not':
                facts.discard(atom(e[1]))
            elif e[0] in ('increase','decrease'):
                key=atom(e[1])
                numbers[key]+=(1 if e[0]=='increase' else -1)*self.number(e[2],old_numbers)
            else:
                facts.add(atom(e))
        for e in es:
            one(e)

    def physical(self,state):
        ids=set(state)
        facts={f for f in self.d['fact_list'] if self.model.ids[f] in ids}
        numbers=dict(self.d['numeric'])
        for key,fluent_ids in self.model.number_facts.items():
            values=[i for i,f in enumerate(fluent_ids) if f in ids]
            if len(values)!=1:
                raise ValueError('Numeric encoding is not one-hot: '+key)
            numbers[key]=Fraction(values[0])
        return facts,numbers

    def check_invariants(self,ignore=()):
        for index,p in self.pending.items():
            if index in ignore:
                continue
            for c in self.d['grounded'][index]['conditions']['over_all']:
                if not self.holds(c):
                    raise ValueError('Invariant: '+self.d['grounded'][index]['name']+' '+str(c))

    # trace가 가리킨 시작·종료를 현재 재생 상태에서 검사하고, 실제 기록에 맞는 효과를 적용한다.
    def step(self,row):
        # 같은 관측 상태를 만드는 결과가 여러 개면 하나를 임의로 확정하지 않는다.
        self.matching_outcomes = []
        t=Fraction(str(row['time']))
        meta=row['action']
        stage=meta['stage']
        kind=meta['kind']
        if t<self.now:
            raise ValueError('Model time went backwards')
        earlier=[p['end'] for p in self.pending.values() if p['end']<t]
        earlier += [at for at in self.calendar if at<t]
        earlier += [at for at,_ in self.scheduled if at<t]
        if earlier:
            raise ValueError('Skipped a required endpoint before '+str(t))
        self.check_invariants()
        observed_facts,observed_numbers=self.physical(row['state'])
        def matches(facts,numbers):
            return facts==observed_facts and all(numbers[k]==v for k,v in observed_numbers.items() if k not in self.model.projected)
        if kind=='calendar':
            if stage=='end':
                if t not in self.calendar:
                    raise ValueError('Calendar not at its declared time')
                for _,at,c in self.d['deadlines']:
                    if at==t and not self.holds(c):
                        raise ValueError('Missed deadline '+str(c))
                self.apply(self.calendar.pop(t),self.facts,self.numbers)
        elif kind=='cooldown':
            effects=meta['effects']
            delay=Fraction(str(meta['delay']))
            if stage=='start':
                if (t+delay,effects) not in self.scheduled:
                    raise ValueError('Untriggered cooldown')
            else:
                if (t,effects) not in self.scheduled:
                    raise ValueError('Cooldown time differs from successful watering completion')
                self.scheduled.remove((t,effects))
                self.apply(effects,self.facts,self.numbers)
        else:
            index=meta['source']
            a=self.d['grounded'][index]
            if kind=='hold' and stage=='start':
                if index not in self.pending or self.pending[index]['start']!=t:
                    raise ValueError('Hold was not started at its observed initiation')
            elif stage in ('start','instant'):
                if index in self.pending:
                    raise ValueError('Same grounded action started twice')
                for c in a['conditions']['at_start']:
                    if not self.holds(c):
                        raise ValueError('Start condition: '+a['name']+' '+str(c))
                old_facts,old_numbers=set(self.facts),dict(self.numbers)
                if a['automatic'] and t!=self.now:
                    raise ValueError('Equipment start was delayed')
                if stage=='instant':
                    possibilities=[]
                    for o in a['outcomes']:
                        if o['probability']<=0:
                            continue
                        f,n=set(self.facts),dict(self.numbers)
                        self.apply(a['effects']['at_start'],f,n)
                        self.apply(o['effects'],f,n)
                        if o['finish_at_start']:
                            self.apply(a['effects']['at_end']+o['completion_effects'],f,n)
                        if matches(f,n):
                            possibilities.append((o,f,n))
                    if not possibilities:
                        raise ValueError('Initiation effect not in transition support: '+a['name'])
                    self.matching_outcomes = [candidate for candidate, _, _ in possibilities]
                    o,self.facts,self.numbers=possibilities[0]
                    if not o['finish_at_start']:
                        self.pending[index]=dict(start=t,end=t+a['duration'],facts=old_facts,numbers=old_numbers,outcome=o)
                else:
                    self.apply(a['effects']['at_start'],self.facts,self.numbers)
                    self.pending[index]=dict(start=t,end=t+a['duration'],facts=old_facts,numbers=old_numbers)
            elif stage=='end':
                p=self.pending.pop(index,None)
                if p is None or p['end']!=t:
                    raise ValueError('Completion duration mismatch: '+a['name'])
                for c in a['conditions']['over_all']+a['conditions']['at_end']:
                    if not self.holds(c):
                        raise ValueError('End condition: '+a['name']+' '+str(c))
                possibilities=[]
                outcomes=[p['outcome']] if 'outcome' in p else a['outcomes']
                for o in outcomes:
                    if o['probability']<=0:
                        continue
                    f,n=set(self.facts),dict(self.numbers)
                    if o['restore_start']:
                        def restore(e):
                            if e[0] in ('increase','decrease'):
                                key=atom(e[1])
                                n[key]-=(1 if e[0]=='increase' else -1)*self.number(e[2],p['numbers'])
                            else:
                                key=atom(e[1] if e[0]=='not' else e)
                                if key in p['facts']:
                                    f.add(key)
                                else:
                                    f.discard(key)
                        for e in a['effects']['at_start']:
                            restore(e)
                    else:
                        self.apply(a['effects']['at_end'],f,n)
                    self.apply(o['completion_effects'] if 'outcome' in p else o['effects'],f,n)
                    if matches(f,n):
                        possibilities.append((o,f,n))
                if not possibilities:
                    raise ValueError('Completion effect not in transition support: '+a['name'])
                if 'outcome' not in p:
                    self.matching_outcomes = [candidate for candidate, _, _ in possibilities]
                o,self.facts,self.numbers=possibilities[0]
                self.scheduled += [(t+delay,eff) for delay,eff in o['delayed']]
        if not matches(self.facts,self.numbers):
            raise ValueError('Physical state mismatch: '+str(meta)+' '+str(self.facts^observed_facts))
        self.check_invariants()
        self.now=t
        self.events+=1
        if row['terminal']:
            if self.pending:
                raise ValueError('Goal reported while physical/equipment actions remain active')
            if not all(self.holds(g) for g in self.d['goals']):
                raise ValueError('Goal does not match source YAML')
        return True

    def report(self):
        return dict(valid=True,events=self.events,model_time=float(self.now),
                    goals_satisfied=all(self.holds(g) for g in self.d['goals']))
