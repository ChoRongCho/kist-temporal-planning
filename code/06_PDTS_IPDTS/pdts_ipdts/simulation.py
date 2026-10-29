"""Observed task-boundary events and a deterministic straight-line controller.

This harness is separate from PDTS/IPDTS. Future event records never enter search.
It does not model action abort, numeric deadlines, or low-level collision avoidance.
"""
from dataclasses import replace
import math
from .model import Automaton, Configuration
from .search import pdts, ipdts, verify_plan


def step_dict(problem,step):
    return {"task":step.proposition,"allocation":[int(i in step.selected) for i in range(len(problem.robots))],
            "robots":[problem.robots[i].name for i in step.selected],"global_before":step.before,
            "global_after":step.after,"stage":step.phase,"stage_after":list(step.phase_after),
            "local_before":step.local_before,"local_after":step.local_after,
            "predicted_positions":[list(x) for x in step.configuration.positions],
            "predicted_ready":list(step.configuration.ready),"predicted_cost":max(step.configuration.ready)}


def result_dict(problem,result):
    out={"status":result.status,"search":result.statistics}
    if result.plan:
        p=result.plan
        out.update(temporary=[step_dict(problem,s) for s in result.temporary],
                   prefix=[step_dict(problem,s) for s in p.prefix],
                   transition=[step_dict(problem,s) for s in p.transition],
                   suffix=[step_dict(problem,s) for s in p.suffix],
                   global_start=p.start_state,predicted_cost=p.cost,
                   accepting_cycle_verified=verify_plan(problem,p))
    return out


def validate_events(data,problem):
    steps=data.get("execution_steps",0)
    if isinstance(steps,bool) or not isinstance(steps,int) or steps<0:
        raise ValueError("execution_steps must be a nonnegative integer")
    events=data.get("events",[])
    if not isinstance(events,list):
        raise ValueError("events must be a list")
    for event in events:
        if not isinstance(event,dict):
            raise ValueError("Events must be objects")
        at=event.get("after_steps")
        if isinstance(at,bool) or not isinstance(at,int) or not 0<=at<steps:
            raise ValueError("Event after_steps must fall before the execution horizon")
        kind=event.get("kind")
        common={"kind","after_steps","name"}
        fields={"temporary_task":{"automaton"},"robot_failure":{"robot"},
                "task_requirements":{"task","requirements"},"region_blocked":{"task"}}
        if kind not in fields or set(event)-common-fields[kind]:
            raise ValueError("Unsupported event type or fields")
        if "name" in event and not isinstance(event["name"],str):
            raise ValueError("Event name must be a string")
        if kind=="temporary_task":
            local=Automaton.from_dict(event["automaton"],"nfa")
            if not local.alphabet<={t.proposition for t in problem.tasks}:
                raise ValueError("Local request refers to unknown abstract tasks")
        elif kind=="robot_failure":
            if event.get("robot") not in {r.name for r in problem.robots}:
                raise ValueError("Failure refers to unknown robot")
        else:
            if event.get("task") not in {t.proposition for t in problem.tasks}:
                raise ValueError("Task update refers to unknown task")
            if kind=="task_requirements":
                req=event.get("requirements")
                if not isinstance(req,dict) or not req or not set(req)<={r.kind for r in problem.robots}:
                    raise ValueError("Requirements need known robot types")
                if any(isinstance(v,bool) or not isinstance(v,int) or v<0 for v in req.values()) or not sum(req.values()):
                    raise ValueError("Updated requirements must be nonnegative integer counts with a nonzero total")
    return steps,events


def verify_temporary(problem,local,steps,global_start):
    """Validate both projected automaton runs for the temporary plan."""
    g=global_start
    local_states=set(local.initial)
    for step in steps:
        label=step.proposition
        if step.before!=g:
            return False
        successors=problem.global_automaton.next(g,label) if label in problem.global_automaton.alphabet else (g,)
        if step.after not in successors:
            return False
        if step.local_before not in local_states:
            return False
        next_states=set(local.next(step.local_before,label)) if label in local.alphabet else {step.local_before}
        if step.local_after not in next_states:
            return False
        local_states={step.local_after}
        g=step.after
    return bool(local_states&local.accepting)


def run(problem,data,search_time=1.0,max_nodes=10000):
    horizon,events=validate_events(data,problem)
    options={"search_time":search_time,"max_nodes":max_nodes}
    if horizon==0:
        result=pdts(problem,**options)
        return {"status":result.status,"success":result.status=="success","mode":"PDTS",
                "plan":result_dict(problem,result),"trace":[],"observed_events":[],"local_requests":[]}
    positions=tuple(r.position for r in problem.robots)
    global_state=None
    phase="pre"
    local=None
    local_state=None
    requests=[]
    plans=[]
    trace=[]
    observed=[]
    commands=[]
    suffix=[]
    clock=0.0
    dirty=True

    def failure(reason):
        return {"status":reason,"success":False,"mode":"PDTS+IPDTS","plans":plans,
                "trace":trace,"observed_events":observed,"local_requests":requests,"time":clock}

    for completed in range(horizon):
        # Only this execution layer sees events; the search gets observed state only.
        for event in events:
            if event["after_steps"]!=completed:
                continue
            kind=event["kind"]
            observed.append({"name":event.get("name",kind),"kind":kind,"after_steps":completed,"time":clock})
            dirty=True
            if kind=="temporary_task":
                if local is not None:
                    return failure("overlapping_local_requests_unsupported")
                local=Automaton.from_dict(event["automaton"],"nfa")
                if len(local.initial)!=1:
                    return failure("multiple_local_initial_states_in_execution_unsupported")
                local_state=local.initial[0]
                requests.append({"name":event.get("name","temporary_task"),"received_after_steps":completed,"completed_after_steps":None})
            elif kind=="robot_failure":
                problem=replace(problem,robots=tuple(replace(r,active=False) if r.name==event["robot"] else r for r in problem.robots))
            elif kind=="region_blocked":
                problem=replace(problem,tasks=tuple(replace(t,enabled=False) if t.proposition==event["task"] else t for t in problem.tasks))
            elif kind=="task_requirements":
                req=tuple(sorted(event["requirements"].items()))
                problem=replace(problem,tasks=tuple(replace(t,requirements=req) if t.proposition==event["task"] else t for t in problem.tasks))
        if local is not None and local_state in local.accepting:
            requests[-1]["completed_after_steps"]=completed
            local=None
            local_state=None
        if dirty:
            config=Configuration(positions,tuple(0.0 for _ in problem.robots))
            root_phase="pre" if phase=="pre" else "tra"
            if local is None:
                result=pdts(problem,config,global_state,root_phase,**options)
            else:
                current_local=replace(local,initial=(local_state,))
                result=ipdts(problem,current_local,config,global_state,root_phase,**options)
                if result.plan and not verify_temporary(problem,current_local,result.temporary,
                                                        result.temporary[0].before if result.temporary else result.plan.start_state):
                    raise RuntimeError("Invalid temporary-plan certificate")
            plans.append({"after_steps":completed,"planner":"IPDTS" if local is not None else "PDTS",**result_dict(problem,result)})
            if result.plan is None:
                return failure(result.status)
            if global_state is None:
                global_state=result.temporary[0].before if result.temporary else result.plan.start_state
            commands=list(result.temporary+result.plan.steps)
            suffix=list(result.plan.suffix)
            dirty=False
        if not commands:
            commands=list(suffix)
        step=commands.pop(0)
        task=problem.task(step.proposition)
        if step.before!=global_state or not task.enabled:
            raise RuntimeError("Execution diverged from the certified plan")
        if any(not problem.robots[i].active for i in step.selected):
            raise RuntimeError("Plan selected a failed robot")
        for kind,count in task.requirements:
            if sum(problem.robots[i].kind==kind for i in step.selected)!=count:
                raise RuntimeError("Execution violates task requirements")
        local_before=local_state
        if local is not None:
            possible=local.next(local_state,step.proposition) if step.proposition in local.alphabet else (local_state,)
            if step.local_after not in possible:
                raise RuntimeError("Execution violates the local task automaton")
            local_state=step.local_after
            if local_state in local.accepting:
                requests[-1]["completed_after_steps"]=completed+1
                local=None
                local_state=None
        duration=max((math.dist(positions[i],task.position)/problem.robots[i].speed for i in step.selected),default=0)
        new_positions=list(positions)
        for i in step.selected:
            new_positions[i]=task.position
        start=clock
        clock+=duration
        trace.append({"step":completed+1,"task":step.proposition,"start":start,"end":clock,
                      "robots":[problem.robots[i].name for i in step.selected],
                      "global_before":global_state,"global_after":step.after,
                      "local_before":local_before,"local_after":step.local_after,
                      "positions":[list(p) for p in new_positions]})
        positions=tuple(new_positions)
        global_state=step.after
        phase=step.phase_after[0]
    if local is not None:
        return failure("local_request_incomplete_at_horizon")
    final=pdts(problem,Configuration(positions,tuple(0.0 for _ in problem.robots)),global_state,
               "pre" if phase=="pre" else "tra",**options)
    plans.append({"after_steps":horizon,"planner":"PDTS-final-certificate",**result_dict(problem,final)})
    return {"status":final.status,"success":final.status=="success","mode":"PDTS+IPDTS",
            "plans":plans,"trace":trace,"observed_events":observed,"local_requests":requests,
            "time":clock,"global_state":global_state,
            "success_definition":"All arrived local requests completed within the finite horizon, and a valid global accepting suffix remains. Infinite physical execution was not simulated."}
