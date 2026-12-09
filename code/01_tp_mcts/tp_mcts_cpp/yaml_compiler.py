"""Fully observed temporal YAML -> reference TP-MCTS Boolean snap input.

Finite quantities, outcome-local rollback contexts, forced same-time equipment
starts and fixed calendar endpoints are input encodings. Search/UCT/PTRPG/
value-backup arithmetic remains in the reference C++ implementation.
"""
from collections import defaultdict
from fractions import Fraction
from itertools import product
import json
from .yaml_grounding import compile_yaml, atom


class ImpossibleBinding(Exception):
    pass


class YamlInput:
    def __init__(self, domain, problem, *, discount=.95):
        self.data = d = compile_yaml(domain, problem, normalized=True)
        if d['domain']['format'] != 'temporal-mdp-v1':
            raise ValueError('TP-MCTS YAML input requires full observability')
        self.scale = d['scale']
        self.discount=Fraction(str(discount))
        if not 0<=self.discount<=1:raise ValueError('Discount must be in [0,1]')
        self.fact_names = list(d['fact_list'])
        self.ids = {f:i for i,f in enumerate(self.fact_names)}
        self.initial = {self.ids[f] for f in d['public']}
        self.goals = set()
        self.actions, self.metadata = [], []
        self.auxiliary = set()
        self.numeric = d['numeric']
        self.mutable = set()
        def scan(e):
            if isinstance(e,list):
                if e[0] in ('increase','decrease'): self.mutable.add(atom(e[1]))
                for child in e[1:]: scan(child)
        for a in d['grounded']:
            for es in a['effects'].values():
                for e in es: scan(e)
            for o in a['outcomes']:
                for e in o['effects'] + o['completion_effects']: scan(e)
        # A counter never read by any guard/effect expression/goal cannot
        # influence action legality or task success. Project it out exactly,
        # rather than inventing a finite cap on repeated equipment cycles.
        reads=set()
        def read(e):
            if not isinstance(e,list):return
            if e[0] in ('increase','decrease'):
                read(e[2]);return
            key=atom(e) if all(not isinstance(x,list) for x in e) else ''
            if key in self.mutable:reads.add(key)
            for child in e[1:]:read(child)
        for a in d['grounded']:
            for terms in [*a['conditions'].values(),*a['effects'].values()]:
                for e in terms:read(e)
            for o in a['outcomes']:
                for e in o['effects']+o['completion_effects']:read(e)
        for g in d['goals']:read(g)
        self.projected=self.mutable-reads;self.mutable-=self.projected
        self.bounds = {}
        for n in self.mutable:
            if n.startswith('(basket-count '): cap=n.replace('basket-count','basket-capacity')
            elif n.startswith('(box-count '): cap=n.replace('box-count','box-capacity')
            elif n.startswith('(water-delivered '): cap=n.replace('water-delivered','water-target')
            elif n.startswith('(loaded-count '):
                raise ValueError('A read loaded-count needs a proven finite bound: '+n)
            elif n=='(ingredient-portions)':
                self.bounds[n]=int(self.numeric[n]+sum(v for k,v in self.numeric.items() if k.startswith('(grocery-portions ')))
                continue
            else: raise ValueError('No exact finite bound for '+n)
            self.bounds[n]=int(self.numeric[cap])
        self.number_facts={}
        for n,bound in self.bounds.items():
            self.number_facts[n]=[self.fact(f'(__number {n} {v})') for v in range(bound+1)]
            value=self.numeric[n]
            if value.denominator!=1 or not 0<=value<=bound: raise ValueError('Invalid finite quantity '+n)
            self.initial.add(self.number_facts[n][int(value)])
        # These encode real quantities, so they must participate in the
        # reference relevance test. Otherwise non-final watering would be
        # incorrectly discarded before water-complete becomes true.
        self.numeric_ids={f for ids in self.number_facts.values() for f in ids}
        self.auxiliary.difference_update(self.numeric_ids)
        shift=[t for t,e in d['tils'] if e==['not',['shift-open']]]
        self.bounded=bool(shift)
        self.horizon = min(shift) if shift else None
        if self.horizon is not None and self.horizon <= 0:
            raise ValueError('Task deadline must be positive')
        self.idles=[self.fact(f'(__idle {i})') for i in range(len(d['grounded']))]
        self.initial.update(self.idles)
        self.goals.update(self.idles)
        self.timers={}
        self.invariants=defaultdict(set)
        self.executions={}
        for i,a in enumerate(d['grounded']):self.compile_action(i,a)
        self.initial_starts=[]
        calendar=defaultdict(list)
        for t,e in d['tils']:calendar[t].append(e)
        deadlines=defaultdict(list)
        for name,t,c in d['deadlines']:deadlines[t].append(c)
        for t in sorted(set(calendar)|set(deadlines)):
            terms=deadlines[t]
            self.pair('__calendar_'+str(t),t,[],terms,[],
                      [dict(probability=Fraction(1),effects=calendar[t],restore_start=False,delayed=[])],
                      {},{},None,dict(kind='calendar',time=float(t)),initial=True)
        for g in d['goals']:
            if g[0] not in d['domain']['predicates']: raise ValueError('Positive fact goals required')
            self.goals.add(self.ids[atom(g)])
        # An invariant is protected from opposite writes while its owner runs.
        for a in self.actions:
            writes=set(a['add'])|set(a['del'])
            for c in a['cases']:
                for o in c['outcomes']:writes |= o['add']|o['del']
            for f in writes:
                signs=[]
                if f in a['add'] or any(f in o['add'] for c in a['cases'] for o in c['outcomes']): signs.append(True)
                if f in a['del'] or any(f in o['del'] for c in a['cases'] for o in c['outcomes']): signs.append(False)
                for sign in signs:
                    for execution in self.invariants.get((f,not sign),()):
                        if a['kind']==2 and a['execution']==execution: continue
                        a['neg'].add(execution)

    def fact(self,name):
        if name not in self.ids:
            self.ids[name]=len(self.fact_names);self.fact_names.append(name)
            self.auxiliary.add(self.ids[name])
        return self.ids[name]

    def number(self,e,b):
        if not isinstance(e,list): return Fraction(str(e))
        if e[0]=='+':return sum(self.number(x,b) for x in e[1:])
        if e[0]=='-':return self.number(e[1],b)-self.number(e[2],b)
        return b.get(atom(e),self.numeric.get(atom(e)))

    def references(self,e):
        if not isinstance(e,list):return set()
        key=atom(e) if all(not isinstance(x,list) for x in e) else ''
        return ({key} if key in self.mutable else set()) | set().union(*(self.references(x) for x in e[1:]))

    def literal(self,e,b):
        if e[0]=='not':
            pos,neg=self.literal(e[1],b);return neg,pos
        if e[0]=='and':
            pos,neg=set(),set()
            for c in e[1:]:
                p,n=self.literal(c,b);pos|=p;neg|=n
            return pos,neg
        if e[0] in ('=','<','<=','>','>='):
            l,r=self.number(e[1],b),self.number(e[2],b)
            ok={'=':l==r,'<':l<r,'<=':l<=r,'>':l>r,'>=':l>=r}[e[0]]
            if not ok:raise ImpossibleBinding()
            return set(),set()
        return {self.ids[atom(e)]},set()

    def effects(self,es,b,valuation):
        add,delete=set(),set()
        for e in es:
            if e[0]=='when':
                try:p,n=self.literal(e[1],b)
                except ImpossibleBinding:continue
                if all(valuation[f] for f in p) and all(not valuation[f] for f in n):
                    a,z=self.effects([e[2]],b,valuation);add|=a;delete|=z
            elif e[0] in ('increase','decrease'):
                key=atom(e[1])
                if key in self.projected:continue
                old=b[key];value=old+(1 if e[0]=='increase' else -1)*self.number(e[2],b)
                if value.denominator!=1 or not 0<=value<=self.bounds[key]:raise ImpossibleBinding()
                delete.add(self.number_facts[key][int(old)]);add.add(self.number_facts[key][int(value)])
            elif e[0]=='not':delete.add(self.ids[atom(e[1])])
            else:add.add(self.ids[atom(e)])
        return add,delete

    def effect_guards(self,es,b):
        result=set()
        for e in es:
            if e[0]=='when':
                try:p,n=self.literal(e[1],b);result|=p|n
                except ImpossibleBinding:pass
                result|=self.effect_guards([e[2]],b)
        return result

    def new_action(self,kind,duration=0,automatic=False):
        return dict(kind=kind,duration=Fraction(duration),pair=-1,execution=-1,
                    pos=set(),neg=set(),add=set(),cases=[],automatic=automatic,same_time=automatic,**{'del':set()})

    def pair(self,name,duration,start_terms,end_terms,start_effects,outcomes,b,before,idle,meta,automatic=False,initial=False):
        end_binding=dict(b)
        reserved_numbers=set()
        for e in start_effects:
            if e[0] in ('increase','decrease'):
                key=atom(e[1])
                if key in self.projected:continue
                reserved_numbers.add(key)
                end_binding[key]+=(1 if e[0]=='increase' else -1)*self.number(e[2],b)
        start=self.new_action(1,duration,automatic);end=self.new_action(2,duration)
        si=len(self.actions);ei=si+1;execution=self.fact('(__execution '+str(len(self.fact_names))+')')
        start.update(pair=ei,execution=execution);end.update(pair=si,execution=execution)
        for c in start_terms:
            p,n=self.literal(c,b);start['pos']|=p;start['neg']|=n
        for n,v in b.items():start['pos'].add(self.number_facts[n][int(v)])
        for f,v in before.items():start['pos' if v else 'neg'].add(f)
        start['add'],start['del']=self.effects(start_effects,b,before)
        start['add'].add(execution);end['pos'].add(execution);end['del'].add(execution)
        if initial:
            installed=self.fact('(__calendar_installed '+str(si)+')')
            self.auxiliary.discard(installed)
            start['neg'].add(installed);start['add'].add(installed)
        if idle is not None:start['del'].add(idle);end['add'].add(idle)
        for key,value in end_binding.items():end['pos'].add(self.number_facts[key][int(value)])
        for c in end_terms:
            p,n=self.literal(c,end_binding);end['pos']|=p;end['neg']|=n
        reads=set()
        for o in outcomes:reads|=self.effect_guards(o['effects'],end_binding)
        reads=sorted(reads)
        for values in product((False,True),repeat=len(reads)):
            valuation=dict(zip(reads,values));cases=[]
            for o in outcomes:
                add,delete=set(),set()
                if o.get('restore_start'):
                    for f,v in before.items():(add if v else delete).add(f)
                    for key in reserved_numbers:
                        add.add(self.number_facts[key][int(b[key])]);delete.add(self.number_facts[key][int(end_binding[key])])
                a,z=self.effects(o['effects'],end_binding,valuation);add|=a;delete|=z
                for delay,eff in o.get('delayed',[]): add.add(self.timer(delay,eff))
                cases.append(dict(probability=o['probability'],add=add,del_=delete))
            end['cases'].append(dict(pos={f for f,v in valuation.items() if v},neg={f for f,v in valuation.items() if not v},outcomes=[dict(probability=o['probability'],add=o['add'],**{'del':o['del_']}) for o in cases]))
        if len(end['cases'])==1 and not end['cases'][0]['pos'] and not end['cases'][0]['neg']:
            outcomes=end['cases'][0]['outcomes']
            if len(outcomes)==1 and outcomes[0]['probability']==1:
                end['add'] |= outcomes[0]['add'];end['del'] |= outcomes[0]['del'];end['cases']=[]
        # timer() may append auxiliary pairs before this pair is committed.
        offset=len(self.actions)-si
        if offset:
            si+=offset;ei+=offset;start['pair']=ei;end['pair']=si
        self.actions += [start,end]
        self.metadata += [dict(meta,stage='start',name=name),dict(meta,stage='end',name=name)]
        if initial:self.initial_starts.append(si)
        return execution,si

    def timer(self,delay,effects):
        key=(str(delay),json.dumps(effects,sort_keys=True))
        if key in self.timers:return self.timers[key]
        trigger=self.fact('(__timer_trigger '+str(len(self.timers))+')');self.timers[key]=trigger
        s=self.new_action(1,delay,True);e=self.new_action(2,delay)
        si=len(self.actions);execution=self.fact('(__timer_execution '+str(trigger)+')')
        s.update(pair=si+1,execution=execution,pos={trigger},add={execution},**{'del':{trigger}})
        add,delete=self.effects(effects,{},{});e.update(pair=si,execution=execution,pos={execution},add=add,**{'del':delete|{execution}})
        self.actions += [s,e];self.metadata += [dict(kind='cooldown',stage='start',delay=float(delay),effects=effects),dict(kind='cooldown',stage='end',delay=float(delay),effects=effects)]
        return trigger

    def compile_action(self,index,source):
        refs=set()
        for terms in [*source['conditions'].values(),*source['effects'].values()]:
            for e in terms:refs |= self.references(e)
        for o in source['outcomes']:
            for e in o['effects']+o['completion_effects']:refs |= self.references(e)
        refs=sorted(refs)
        for values in product(*(range(self.bounds[n]+1) for n in refs)):
            b=dict(zip(refs,map(Fraction,values)))
            try:self.variant(index,source,b)
            except ImpossibleBinding:continue

    def variant(self,index,a,b):
        if any(e[0]=='when' for e in a['effects']['at_start']):
            raise ValueError('Conditional start reservations are not used by these inputs')
        pos,neg=set(),set()
        for c in a['conditions']['at_start']:
            p,n=self.literal(c,b);pos|=p;neg|=n
        start_add,start_del=self.effects(a['effects']['at_start'],b,{})
        # Invariants hold immediately after own start effects.
        for c in a['conditions']['over_all']:
            p,n=self.literal(c,b)
            if p&start_del or n&start_add:raise ImpossibleBinding()
            pos |= p-start_add;neg |= n-start_del
        if pos&neg:raise ImpossibleBinding()
        writes=(start_add|start_del)-self.auxiliary-self.numeric_ids
        unknown=sorted(writes-pos-neg)
        for values in product((False,True),repeat=len(unknown)):
            before={f:True for f in writes&pos};before.update({f:False for f in writes&neg});before.update(zip(unknown,values))
            start_terms=[[self.fact_names[f][1:-1].split()[0],*self.fact_names[f][1:-1].split()[1:]] for f in pos]
            start_terms += [['not',[self.fact_names[f][1:-1].split()[0],*self.fact_names[f][1:-1].split()[1:]]] for f in neg]
            meta=dict(kind='automatic' if a['automatic'] else 'physical',source=index,action=a['name'])
            if a['transition_at_start']:
                self.initiation(index,a,b,before,start_terms,meta)
                continue
            outcomes=[]
            for o in a['outcomes']:
                if not o['probability']:continue
                effects=list(o['effects']) if o['restore_start'] else a['effects']['at_end']+o['effects']
                outcomes.append(dict(o,effects=effects))
            execution,_=self.pair(a['name'],a['duration'],start_terms,a['conditions']['over_all']+a['conditions']['at_end'],a['effects']['at_start'],outcomes,b,before,self.idles[index],meta,a['automatic'])
            for c in a['conditions']['over_all']:
                p,n=self.literal(c,b)
                for f in p:self.invariants[f,True].add(execution)
                for f in n:self.invariants[f,False].add(execution)

    def initiation(self,index,a,b,before,start_terms,meta):
        begin=self.new_action(0);begin['add'],begin['del']=self.effects(a['effects']['at_start'],b,before)
        for c in start_terms:
            p,n=self.literal(c,b);begin['pos']|=p;begin['neg']|=n
        for n,v in b.items():begin['pos'].add(self.number_facts[n][int(v)])
        for f,v in before.items():begin['pos' if v else 'neg'].add(f)
        begin['del'].add(self.idles[index]);outcomes=[]
        for k,o in enumerate(a['outcomes']):
            if not o['probability']:continue
            add,delete=self.effects(o['effects'],b,{})
            if o['finish_at_start']:
                x,y=self.effects(a['effects']['at_end']+o['completion_effects'],b,{});add|=x;delete|=y;add.add(self.idles[index])
            else:
                trigger=self.fact(f'(__hold_trigger {index} {len(self.actions)} {k})');add.add(trigger)
                trigger_expr=['__hold_trigger',str(index),str(len(self.actions)),str(k)]
                execution,_=self.pair(a['name'],a['duration'],[trigger_expr],a['conditions']['over_all']+a['conditions']['at_end'],[['not',trigger_expr]],
                        [dict(probability=Fraction(1),effects=a['effects']['at_end']+o['completion_effects'],restore_start=False,delayed=[])],
                        {},{},self.idles[index],dict(meta,kind='hold'),True)
                for c in a['conditions']['over_all']:
                    p,n=self.literal(c,b)
                    for f in p:self.invariants[f,True].add(execution)
                    for f in n:self.invariants[f,False].add(execution)
            outcomes.append(dict(probability=o['probability'],add=add,**{'del':delete}))
        begin['cases']=[dict(pos=set(),neg=set(),outcomes=outcomes)]
        self.actions.append(begin);self.metadata.append(dict(meta,stage='instant'))

    def serialize(self):
        def bits(xs):return str(len(xs))+' '+ ' '.join(map(str,sorted(xs)))
        def exact(x):return str(x.numerator)+'/'+str(x.denominator)
        def ticks(x):return Fraction(x)*self.scale
        deadline = float(self.horizon) if self.bounded else 'inf'
        # The exact STN field is unused when bounded_horizon is false.
        exact_deadline = exact(ticks(self.horizon)) if self.bounded else '0/1'
        header=f'TPMCTS5 {len(self.fact_names)} {len(self.actions)} {deadline} {float(self.discount)} 0 {len(self.initial_starts)} '
        header+=' '.join(map(str,self.initial_starts))+f' {exact_deadline} {self.scale}/1 0/1 {int(self.bounded)}'
        out=[header,bits(range(len(self.fact_names))),bits(self.initial),bits(self.goals)]
        for a in self.actions:
            out.append(f'{a["kind"]} {a["pair"]} {float(a["duration"])} {a["execution"]} {exact(ticks(a["duration"]))} {exact(ticks(a["duration"]))} {int(a["automatic"])} {int(a["same_time"])}')
            out += [bits(a[k]) for k in ('pos','neg','add','del')]
            out.append(bits(a['add']-self.auxiliary))
            out.append(str(len(a['cases'])))
            if a['cases']:
                # Replace the count above: cases belong to ONE distribution.
                out[-1]='1'
                affected=set().union(*(o['add']|o['del'] for c in a['cases'] for o in c['outcomes']))-self.auxiliary
                out += [bits(affected),str(len(a['cases']))]
                for c in a['cases']:
                    out += [bits(c['pos']),bits(c['neg']),str(len(c['outcomes']))]
                    for o in c['outcomes']:
                        out += [str(float(o['probability'])),bits(o['add']),bits(o['del'])]
        return '\n'.join(out)+'\n'

    def symbols(self):
        return dict(facts=self.fact_names,actions=self.metadata,scale=self.scale,bounded_horizon=self.bounded,
                    evaluation_horizon=float(self.horizon) if self.bounded else None,numeric_bounds=self.bounds,
                    projected_write_only_counters=sorted(self.projected))
