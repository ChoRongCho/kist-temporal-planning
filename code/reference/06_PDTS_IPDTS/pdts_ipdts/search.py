"""Algorithms 1–6, with explicit automata and bounded Python search."""
from dataclasses import dataclass, field
import heapq
import math
import time
from .model import Configuration, Problem


class Infeasible(ValueError):
    pass


class SearchLimit(Exception):
    pass


@dataclass
class Budget:
    seconds: float = 1.0
    max_nodes: int = 10000
    started: float = field(default_factory=time.perf_counter)
    generated: int = 0
    expanded: int = 0
    pruned: int = 0
    limit: str = ""

    def checkpoint(self):
        if time.perf_counter()-self.started >= self.seconds:
            self.limit="search_time"
            raise SearchLimit

    def new_node(self):
        self.checkpoint()
        if self.generated>=self.max_nodes:
            self.limit="max_nodes"
            raise SearchLimit
        self.generated+=1

    def stats(self):
        return {"generated":self.generated,"expanded":self.expanded,"pruned":self.pruned,
                "seconds":time.perf_counter()-self.started,"limit":self.limit,
                "search_exhausted":not bool(self.limit)}


@dataclass(frozen=True)
class Step:
    proposition: str
    selected: tuple
    before: str
    after: str
    phase: str
    phase_after: tuple
    configuration: Configuration
    local_before: str = None
    local_after: str = None


@dataclass
class Node:
    global_state: str
    local_state: str
    phase: tuple
    configuration: Configuration
    parent: int
    step: Step
    visited: frozenset
    live: bool = True
    children: list = field(default_factory=list)

    @property
    def cost(self):
        return max(self.configuration.ready,default=0)

    @property
    def key(self):
        return self.global_state,self.local_state,self.phase


@dataclass(frozen=True)
class Plan:
    prefix: tuple
    transition: tuple
    suffix: tuple
    start_state: str
    end_configuration: Configuration
    cost: float

    @property
    def steps(self):
        return self.prefix+self.transition+self.suffix


@dataclass
class Result:
    status: str
    plan: Plan = None
    temporary: tuple = ()
    statistics: dict = field(default_factory=dict)


def request_response(problem,configuration,task):
    """Algorithm 3: select the earliest-arriving robots separately by type."""
    if not task.enabled:
        raise Infeasible("Task is disabled")
    arrivals=[configuration.ready[i]+math.dist(configuration.positions[i],task.position)/r.speed
              for i,r in enumerate(problem.robots)]
    selected=[]
    for kind,count in task.requirements:
        eligible=sorted((i for i,r in enumerate(problem.robots) if r.active and r.kind==kind),
                        key=lambda i:(arrivals[i],problem.robots[i].name))
        if len(eligible)<count:
            raise Infeasible("Insufficient robots of type "+kind)
        selected.extend(eligible[:count])
    finish=max([*configuration.ready,*[arrivals[i] for i in selected]])
    positions=list(configuration.positions)
    ready=list(configuration.ready)
    for i in selected:
        positions[i]=task.position
        ready[i]=finish
    return tuple(sorted(selected)),Configuration(tuple(positions),tuple(ready))


def advance_phase(phase,state,accepting):
    name,anchor=phase
    if name=="done":
        return phase
    if name=="suf" and state==anchor:
        return ("done",anchor)
    if state not in accepting:
        return phase
    if name=="pre":
        return ("tra",None)
    if name=="tra":
        return ("suf",state)
    return phase


class Tree:
    def __init__(self,budget):
        self.budget=budget
        self.nodes=[]
        self.best={}
        self.open=[]

    def remove(self,index):
        node=self.nodes[index]
        if not node.live:
            return
        node.live=False
        if self.best.get(node.key)==index:
            del self.best[node.key]
        for child in node.children:
            self.remove(child)

    def add(self,node,terminal=False):
        self.budget.new_node()
        previous=self.best.get(node.key)
        if previous is not None:
            old=self.nodes[previous]
            # Stable ties retain the first branch, rather than deleting equal-cost paths.
            if old.cost<=node.cost:
                self.budget.pruned+=1
                return None
            self.remove(previous)
            self.budget.pruned+=1
        index=len(self.nodes)
        self.nodes.append(node)
        if node.parent is not None:
            self.nodes[node.parent].children.append(index)
        self.best[node.key]=index
        if not terminal:
            heapq.heappush(self.open,(node.cost,index))
        return index

    def path(self,index):
        path=[]
        while self.nodes[index].parent is not None:
            node=self.nodes[index]
            path.append(node.step)
            index=node.parent
        return tuple(reversed(path)),self.nodes[index].global_state


def validate_root(problem,configuration,state,phase):
    if state not in problem.global_automaton.states or phase not in ("pre","tra"):
        raise ValueError("Invalid global root state or stage")
    if len(configuration.positions)!=len(problem.robots) or len(configuration.ready)!=len(problem.robots):
        raise ValueError("Configuration does not match robots")
    if any(not math.isfinite(v) or v<0 for v in configuration.ready):
        raise ValueError("Ready times must be finite and nonnegative")
    if any(len(p)!=2 or any(not math.isfinite(v) for v in p) for p in configuration.positions):
        raise ValueError("Configuration positions must be finite 2D points")


def pdts(problem,configuration=None,state=None,phase="pre",search_time=1.0,max_nodes=10000,budget=None):
    """Construct a prefix, transition and nonempty accepting suffix cycle."""
    configuration=configuration or problem.initial_configuration()
    budget=budget or Budget(search_time,max_nodes)
    tree=Tree(budget)
    states=(state,) if state is not None else problem.global_automaton.initial
    try:
        for initial in states:
            validate_root(problem,configuration,initial,phase)
            visited=frozenset() if state is not None or initial in problem.global_automaton.accepting else frozenset([initial])
            tree.add(Node(initial,None,(phase,None),configuration,None,None,visited))
        while tree.open:
            budget.checkpoint()
            _,index=heapq.heappop(tree.open)
            node=tree.nodes[index]
            if not node.live:
                continue
            budget.expanded+=1
            for task in problem.tasks:
                if task.proposition not in problem.global_automaton.alphabet:
                    continue
                for target in problem.global_automaton.next(node.global_state,task.proposition):
                    budget.checkpoint()
                    if target in node.visited:
                        continue
                    try:
                        selected,config=request_response(problem,node.configuration,task)
                    except Infeasible:
                        continue
                    new_phase=advance_phase(node.phase,target,problem.global_automaton.accepting)
                    visited=(node.visited|{target}) if new_phase==node.phase else frozenset()
                    step=Step(task.proposition,selected,node.global_state,target,node.phase[0],new_phase,config)
                    child=Node(target,None,new_phase,config,index,step,visited)
                    tree.add(child,terminal=new_phase[0]=="done")
    except SearchLimit:
        pass
    ends=[i for i,n in enumerate(tree.nodes) if n.live and n.phase[0]=="done"]
    if not ends:
        return Result("search_limit" if budget.limit else "no_plan",statistics=budget.stats())
    end=min(ends,key=lambda i:(tree.nodes[i].cost,i))
    steps,start=tree.path(end)
    plan=Plan(tuple(s for s in steps if s.phase=="pre"),tuple(s for s in steps if s.phase=="tra"),
              tuple(s for s in steps if s.phase=="suf"),start,tree.nodes[end].configuration,tree.nodes[end].cost)
    if not verify_plan(problem,plan):
        raise RuntimeError("PDTS produced an invalid accepting-cycle certificate")
    return Result("success",plan=plan,statistics=budget.stats())


def viable_global_states(problem):
    """Reach an accepting cycle using currently enabled, assignable tasks."""
    automaton=problem.global_automaton
    edges={s:set() for s in automaton.states}
    for task in problem.tasks:
        try:
            request_response(problem,problem.initial_configuration(),task)
        except Infeasible:
            continue
        for s in automaton.states:
            edges[s].update(automaton.next(s,task.proposition))
    def reachable(start):
        seen=set()
        pending=list(edges[start])
        while pending:
            s=pending.pop()
            if s not in seen:
                seen.add(s)
                pending.extend(edges[s]-seen)
        return seen
    recurrent={s for s in automaton.accepting if s in reachable(s)}
    return {s for s in automaton.states if s in recurrent or reachable(s)&recurrent}


def ipdts(problem,local,configuration=None,state=None,phase="pre",search_time=1.0,max_nodes=10000):
    """Algorithm 6: Get_Local, conflict-gated Get_Global, then PDTS continuation."""
    if local.kind!="nfa" or not local.alphabet<={t.proposition for t in problem.tasks}:
        raise ValueError("IPDTS needs a local NFA over known abstract tasks")
    configuration=configuration or problem.initial_configuration()
    states=(state,) if state is not None else problem.global_automaton.initial
    budget=Budget(search_time,max_nodes)
    tree=Tree(budget)
    viable=viable_global_states(problem)
    global_auto=problem.global_automaton
    conflict_expansions=0
    try:
        for initial in states:
            validate_root(problem,configuration,initial,phase)
            for local_initial in local.initial:
                tree.add(Node(initial,local_initial,(phase,None),configuration,None,None,
                              frozenset([(initial,local_initial)])),terminal=local_initial in local.accepting)
        while tree.open:
            budget.checkpoint()
            _,index=heapq.heappop(tree.open)
            node=tree.nodes[index]
            if not node.live:
                continue
            budget.expanded+=1
            candidates=[]
            conflict=False
            for task in problem.tasks:
                label=task.proposition
                local_targets=local.next(node.local_state,label)
                if not local_targets:
                    continue
                global_targets=global_auto.next(node.global_state,label) if label in global_auto.alphabet else (node.global_state,)
                if not global_targets:
                    conflict=True
                candidates.extend((task,g,l) for g in global_targets for l in local_targets)
            if conflict:
                conflict_expansions+=1
                for task in problem.tasks:
                    if task.proposition in global_auto.alphabet-local.alphabet:
                        candidates.extend((task,g,node.local_state) for g in global_auto.next(node.global_state,task.proposition))
            for task,g,l in candidates:
                budget.checkpoint()
                if g not in viable or (g,l) in node.visited:
                    continue
                try:
                    selected,config=request_response(problem,node.configuration,task)
                except Infeasible:
                    continue
                new_phase=advance_phase(node.phase,g,global_auto.accepting) if task.proposition in global_auto.alphabet else node.phase
                visited=(node.visited|{(g,l)}) if new_phase==node.phase else frozenset()
                step=Step(task.proposition,selected,node.global_state,g,"temporary",new_phase,config,node.local_state,l)
                tree.add(Node(g,l,new_phase,config,index,step,visited),terminal=l in local.accepting)
    except SearchLimit:
        pass
    candidates=sorted((i for i,n in enumerate(tree.nodes) if n.live and n.local_state in local.accepting and n.global_state in viable),
                      key=lambda i:(tree.nodes[i].cost,i))
    for end in candidates:
        node=tree.nodes[end]
        remainder=pdts(problem,node.configuration,node.global_state,"pre" if node.phase[0]=="pre" else "tra",budget=budget)
        if remainder.plan is not None:
            temporary,_=tree.path(end)
            stats=budget.stats()
            stats["conflict_expansions"]=conflict_expansions
            return Result("success",plan=remainder.plan,temporary=temporary,statistics=stats)
        if budget.limit:
            break
    stats=budget.stats()
    stats["conflict_expansions"]=conflict_expansions
    return Result("search_limit" if budget.limit else "no_plan",statistics=stats)


def verify_plan(problem,plan):
    """Check transitions and a nonempty closed suffix containing acceptance."""
    if not plan.suffix:
        return False
    state=plan.start_state
    for step in plan.steps:
        if step.before!=state or step.after not in problem.global_automaton.next(state,step.proposition):
            return False
        state=step.after
        task=problem.task(step.proposition)
        selected=set(step.selected)
        if len(selected)!=len(step.selected) or any(i<0 or i>=len(problem.robots) for i in selected):
            return False
        if not task.enabled or any(not problem.robots[i].active for i in selected):
            return False
        counts={kind:sum(problem.robots[i].kind==kind for i in selected) for kind,_ in task.requirements}
        if counts!=dict(task.requirements) or sum(counts.values())!=len(selected):
            return False
    loop_start=plan.suffix[0].before
    return state==loop_start and bool({loop_start,*[s.after for s in plan.suffix]}&problem.global_automaton.accepting)
