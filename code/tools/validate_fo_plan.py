#!/usr/bin/env python3
"""Replay these FO durative PDDL benchmarks. A focused checker, not VAL certification.

Usage: python3 code/tools/validate_fo_plan.py DOMAIN PROBLEM PLAN_OR_LOG [OUTPUT_JSON]
Supports conjunctive Boolean/numeric fixed-duration inputs and hard within
constraints, including the nominal offline Machine Shop/Match Cellar. Does not implement partial observability, conditional effects or
instantaneous actions from the native TP-MCTS paper bundles.
"""
from pathlib import Path
import re,json,collections,hashlib,sys

def parse(path):
    stack=[];out=[]
    for token in re.findall(r'\(|\)|[^\s()]+',re.sub(r';[^\n]*','',Path(path).read_text()).lower()):
        if token=='(':
            node=[];(stack[-1] if stack else out).append(node);stack.append(node)
        elif token==')':stack.pop()
        else:stack[-1].append(token)
    assert not stack and len(out)==1
    return out[0]
def section(tree,key):return next(n for n in tree if isinstance(n,list) and n[0]==key)

def replay(domain,problem,plan):
    d=parse(domain);p=parse(problem);actions={a[1]:dict(zip(a[2::2],a[3::2])) for a in d if isinstance(a,list) and a[0]==':durative-action'}
    facts=set();nums={};events=collections.defaultdict(lambda:{'start':[],'end':[],'til':[]})
    for x in section(p,':init')[1:]:
        if x[0]=='=':nums[tuple(x[1])]=float(x[2])
        elif x[0]=='at' and len(x)==3 and re.fullmatch(r'\d+(?:\.\d+)?',str(x[1])):events[float(x[1])]['til'].append(x[2])
        else:facts.add(tuple(x))
    # Independent benchmark intent check: a missing goal must not make a bad
    # instance look valid merely because its weaker PDDL goal was satisfied.
    if section(d, 'domain')[1] == 'butler-fo':
        rooms = {f[1] for f in facts if f[0] == 'room'}
        clean_goals = {g[1] for g in section(p, ':goal')[1][1:] if g[0] == 'clean'}
        assert rooms == clean_goals, ('missing final clean goals', sorted(rooms - clean_goals))
    def num(x):
        if not isinstance(x,list):return float(x)
        if x[0]=='+':return sum(num(v) for v in x[1:])
        if x[0]=='-':return num(x[1])-num(x[2])
        return nums[tuple(x)]
    def holds(x):
        if x[0]=='and':return all(holds(v) for v in x[1:])
        if x[0]=='not':return not holds(x[1])
        if x[0] in ['=','<','>','<=','>=']:
            l,r=num(x[1]),num(x[2]);eps=1e-7
            return {'=':abs(l-r)<=eps,'<':l<r-eps,'>':l>r+eps,'<=':l<=r+eps,'>=':l>=r-eps}[x[0]]
        return tuple(x) in facts
    deadlines=[]
    constraints=next((s[1] for s in p if isinstance(s,list) and s and s[0]==':constraints'),None)
    if constraints is not None:
        terms=constraints[1:] if constraints[0]=='and' else [constraints]
        for term in terms:
            assert len(term)==3 and term[0]=='within',('unsupported hard constraint',term)
            deadlines.append({'time':float(term[1]),'condition':term[2],'satisfied':holds(term[2])})
    def observe_deadlines(now):
        for deadline in deadlines:
            if now<=deadline['time']+1e-7 and holds(deadline['condition']):deadline['satisfied']=True
    def reads(x):
        if x[0]=='and':return set().union(*(reads(v) for v in x[1:]))
        if x[0]=='not':return reads(x[1])
        if x[0] in ['=','<','>','<=','>=']:
            def functions(v):
                if not isinstance(v,list):return set()
                if v[0] in ['+','-']:return set().union(*(functions(y) for y in v[1:]))
                return {tuple(v)}
            return functions(x[1])|functions(x[2])
        return {tuple(x)}
    rows=[];active={};robot_names={n for n,a in actions.items() if ['at','start',['not',['robot-idle']]] in a[':effect'][1:]}
    for match in re.finditer(r'^(\d+(?:\.\d+)?): \(([^()]+)\)\s+\[(\d+(?:\.\d+)?)\]',Path(plan).read_text().lower(),re.M):
        start=float(match[1]);bits=match[2].split();a=actions[bits[0]];args=bits[1:];params=a[':parameters'];assert len(params)==len(args)
        binding=dict(zip(params,args))
        def sub(x):return [sub(v) for v in x] if isinstance(x,list) else binding.get(x,x)
        duration=float(match[3]);assert abs(duration-num(sub(a[':duration'][2])))<1e-6
        row={'id':len(rows),'name':bits[0],'args':args,'start':start,'end':round(start+duration,6),'condition':sub(a[':condition']),'effect':sub(a[':effect'])}
        rows.append(row);events[start]['start'].append(row);events[row['end']]['end'].append(row)
    assert rows,'No plan'
    makespan=max(r['end'] for r in rows)
    meal_completion={}
    if section(d, 'domain')[1] == 'butler-fo':
        # Check the user contract independently, even if a future domain edit
        # accidentally drops the plating window again. Times are since 08:00.
        goals=section(p, ':goal')[1][1:]
        for meal,release,deadline in [('breakfast',0,3600),('dinner',28800,32400)]:
            assert ['plated',meal] in goals,('missing final plated goal',meal)
            plating=[r for r in rows if r['name']=='plate_meal' and r['args'][0]==meal]
            assert len(plating)==1,('expected one plating',meal,len(plating))
            row=plating[0]
            assert row['start']>=release and row['end']<deadline,('meal plating deadline',meal,row['start'],row['end'],release,deadline)
            meal_completion[meal]={'plating_start':row['start'],'plated_at':row['end'],'deadline':deadline}
    def invariants(now):
        for row in active.values():
            for c in row['condition'][1:]:
                if c[:2]==['over','all']:assert holds(c[2]),('invariant',now,row['name'],c[2])
        assert sum(r['name'] in robot_names for r in active.values())<=1,('concurrent robot work',now)
        if ('ingredient-portions',) in nums:assert nums[('ingredient-portions',)]>=0
        for key,n in nums.items():
            if key[0] in ['basket-count','box-count']:
                assert 0<=n<=nums[(key[0].replace('count','capacity'),*key[1:])],('capacity',now,key,n)
            if key[0]=='water-delivered':assert n<=nums[('water-target',*key[1:])],('water overdelivery',now,key,n)
    for now,h in sorted(events.items()):
        if now>makespan+1e-7:break
        invariants(now);updates=[]
        for phase in ['start','end']:
            for row in h[phase]:
                cond=[c[2] for c in row['condition'][1:] if c[:2]==['at',phase]]
                for c in cond:assert holds(c),('condition',now,row['name'],phase,c)
                eff=[e[2] for e in row['effect'][1:] if e[:2]==['at',phase]]
                rd=set().union(*(reads(c) for c in cond)) if cond else set()
                wr=set().union(*(reads(e[1]) if e[0] in ['not','increase','decrease'] else reads(e) for e in eff)) if eff else set()
                updates.append((rd,wr,eff))
        for e in h['til']:updates.append((set(),reads(e[1]) if e[0]=='not' else reads(e),[e]))
        for i,(r1,w1,_) in enumerate(updates):
            for r2,w2,_ in updates[i+1:]:
                assert not (r1&w2 or r2&w1),('no-moving-target',now,r1&w2,r2&w1)
                assert not w1&w2,('conflicting writes',now,w1&w2)
        add=[];delete=[];numeric=[]
        for _,_,eff in updates:
            for e in eff:
                if e[0]=='not':delete.append(tuple(e[1]))
                elif e[0] in ['increase','decrease']:numeric.append((tuple(e[1]),num(e[2])*(1 if e[0]=='increase' else -1)))
                else:add.append(tuple(e))
        facts.difference_update(delete);facts.update(add)
        for key,delta in numeric:nums[key]+=delta
        for row in h['end']:active.pop(row['id'])
        for row in h['start']:active[row['id']]=row
        invariants(now)
        observe_deadlines(now)
    assert not active
    assert all(d['satisfied'] for d in deadlines),('within deadline missed',deadlines)
    goal=section(p,':goal')[1];assert holds(goal),('goal',[g for g in goal[1:] if not holds(g)])
    water={key[1]:n for key,n in nums.items() if key[0]=='water-delivered'}
    for stem,n in water.items():assert n>=nums[('water-target',stem)],('water target',stem,n)
    baskets={key[1]:n for key,n in nums.items() if key[0]=='basket-count'}
    assert all(n==0 for n in baskets.values()),('final basket not empty',baskets)
    for key,value in nums.items():
        if key[0]=='loaded-count':assert value==0,('remaining laundry',key,value)
    # Check dose spacing independently of the logical final goals.
    presses=collections.defaultdict(list)
    for row in rows:
        if row['name']=='press_water_switch':presses[row['args'][0]].append(row)
    for stem,seq in presses.items():
        for a,b in zip(sorted(seq,key=lambda r:r['start']),sorted(seq,key=lambda r:r['start'])[1:]):
            assert b['start']-a['end']>=1800-1e-6,('cooldown gap',stem,a['end'],b['start'])
    return {'status':'replayed','action_count':len(rows),'goal_count':len(goal)-1,'makespan_seconds':makespan,
      'action_counts':dict(collections.Counter(r['name'] for r in rows)), 'final_water_delivered':water,'final_basket_counts':baskets,
      'meal_completion':meal_completion,'hard_within_constraints':deadlines,
      'checks':['start/end conditions','invariants at all happenings','endpoint no-moving-target and write conflicts','robot serialization','numeric capacities','all final goals','actual water targets','actual empty baskets','watering interval']+(['breakfast and dinner plating deadlines (independent intent check)'] if meal_completion else []),
      'limitations':['custom replay, not VAL certification'],'input_sha256':{str(path):hashlib.sha256(Path(path).read_bytes()).hexdigest() for path in [domain,problem]}}
if __name__=='__main__':
    if len(sys.argv) not in [4,5]:
        raise SystemExit(__doc__)
    try:
        result=replay(*sys.argv[1:4])
    except (AssertionError, KeyError, ValueError) as exc:
        result={'status':'failed','reason':str(exc),'limitations':['custom replay, not VAL certification']}
    print(json.dumps(result,indent=2))
    if len(sys.argv)>4:Path(sys.argv[4]).write_text(json.dumps(result,indent=2)+'\n')
    raise SystemExit(0 if result['status']=='replayed' else 1)
