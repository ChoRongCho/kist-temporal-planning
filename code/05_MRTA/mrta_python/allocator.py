"""Interpret getConstantScenarioValues and heuristicTaskAllocator in Python.

Source: multirobot-use/mrta_heuristic_planner, commit c69509e8d2370f55824519dda0a13252e1817415.
Derived under its MIT license (see LICENSE). Internal task/robot/slot indices
remain one-based to make the translation auditable against the MATLAB source.
MILP, visualization and the experimental v10/v11 samplers are not ported.
"""
from copy import deepcopy
import math
import random
import time

TOL = 1e-6


class AllocationFailure(ValueError):
    """The original heuristic cannot construct a feasible allocation."""


class PlanningTimeout(Exception):
    pass


def point(value):
    return tuple(value[k] for k in ('x', 'y', 'z'))


def columns(edges):
    return [[edge[i] for edge in edges] for i in range(4)] if edges else []


def inverse(value):
    return math.inf if value == 0 else 1/value


class Allocator:
    def __init__(self, data, seed=0, seconds=60, started=None, agents=None, tasks=None):
        self.started = time.perf_counter() if started is None else started
        self.seconds, self.rng = seconds, random.Random(seed)
        self.agents = [None] + deepcopy(agents if agents is not None else data['agents'])
        self.tasks = [None] + deepcopy(tasks if tasks is not None else data['tasks'])
        self.A, self.T = len(self.agents)-1, len(self.tasks)-1
        self.synchs, self.relays, self.order = [], [], []
        self.constants()

    def checkpoint(self):
        if time.perf_counter()-self.started >= self.seconds:
            raise PlanningTimeout('MRTA Python planning exceeded its wall-clock budget')

    def constants(self):
        """getConstantScenarioValues.m: safety reserve, travel, nf/nr/nc/f."""
        self.checkpoint()
        recharge = self.tasks[1]
        max_distance = max(math.dist(point(t['wp']), point(recharge['wp'])) for t in self.tasks[2:])
        self.travel = {}
        for ai, a in enumerate(self.agents[1:], 1):
            a['Ft_saf'] = max(max_distance, math.dist(point(a['P0']), point(recharge['wp'])))/a['ts']
            for ti, t in enumerate(self.tasks[1:], 1):
                self.checkpoint()
                for previous in range(self.T+1):
                    origin = a['P0'] if previous == 0 else self.tasks[previous]['wp']
                    self.travel[ai, ti, previous] = math.dist(point(origin), point(t['wp']))/a['ts']
        max_travel = max(self.travel.values())
        for ti, t in enumerate(self.tasks[1:], 1):
            self.checkpoint()
            if ti == 1:
                t.update(nr=0, nc=self.A, ex=self.A, cf=1, nf=1, f=0, na=0)
                continue
            needed = int(t['N']) if t['N_hardness'] else 1
            compatible = [a for a in self.agents[1:] if a['type'] in t['Hr']]
            capacities = sorted([a['Ft']-a['Ft_saf']-max_travel for a in compatible], reverse=True)
            if len(capacities) < needed or not capacities or min(capacities) <= 0:
                raise AllocationFailure('No sufficient flight capacity for '+t['name'])
            decomposable = t['Fragmentability'] or t['Relayability']
            available = min(capacities) if decomposable else capacities[needed-1]
            work = t['Te']*(1+t['Fl']/100)
            excess = len(compatible)-needed
            correction = 1
            if t['Relayability'] and work > available:
                if excess == 0:
                    raise AllocationFailure('No extra robots to perform relays for '+t['name'])
                correction = math.ceil(needed/excess)
            if not decomposable:
                if work > available:
                    raise AllocationFailure('Insufficient flight capacity for '+t['name'])
                fragments = 1
            else:
                if available <= recharge['Te']:
                    raise AllocationFailure('Recharge overhead leaves no task capacity for '+t['name'])
                fragments = math.ceil(correction*work/(available-recharge['Te']))
            t.update(nr=needed, na=needed, nc=len(compatible), ex=excess, cf=correction,
                     nf=fragments, f=math.floor((available-recharge['Te'])/(work/fragments)))

    def duration(self, task):
        t = self.tasks[task]
        return t['Te']/t['nf'] + (t['Te']*t['Fl']/100 if t['nf'] > 1 and t['Fragmentability'] else 0)

    def delay(self, agent, slot):
        values = self.agents[agent].get('delay_s', [])
        return values[slot] if slot < len(values) else 0.

    def makespan(self):
        return max((a['tfin_s'][len(a['queue'])-1] for a in self.agents[1:]), default=0.)

    def information(self, task):
        """compatibleRobotsTimeInformation, MATLAB lines 833–871."""
        finish, charged, remaining = {}, {}, {}
        duration = self.duration(task)
        for ai, a in enumerate(self.agents[1:], 1):
            self.checkpoint()
            if a['type'] not in self.tasks[task]['Hr']:
                continue
            last = len(a['queue'])-1
            previous = a['queue'][last]
            delay = self.delay(ai,last+1)
            # Preserve the original strict full-flight feasibility check.
            if (self.travel[ai,task,1]+duration+self.travel[ai,1,task] >= a['Ft']-a['Ft_saf']):
                continue
            if a['Ft']-a['Ft_saf']-a['ac_Ft_s'][last]-delay-self.travel[ai,1,previous] < 0:
                continue
            finish[ai] = a['tfin_s'][last]+self.travel[ai,task,previous]+delay
            charged[ai] = a['tfin_s'][last]+self.travel[ai,1,previous]+self.duration(1)+self.travel[ai,task,1]+delay
            remaining[ai] = a['Ft']-a['Ft_saf']-a['ac_Ft_s'][last]-self.travel[ai,task,previous]-self.travel[ai,1,task]-delay
        if len(finish) < self.tasks[task]['nr']:
            raise AllocationFailure('Not enough compatible robots for '+self.tasks[task]['name'])
        return finish, charged, remaining

    def waiting(self, ai, task, precharge, coalition_end):
        a = self.agents[ai]
        last = len(a['queue'])-1
        origin = a['queue'][last]
        travel = self.travel[ai,task,origin]
        if precharge:
            travel = self.travel[ai,1,origin]+self.duration(1)+self.travel[ai,task,1]
        wait = coalition_end-self.delay(ai,last+1)-self.duration(task)-travel-a['tfin_s'][last]
        if wait < -TOL:
            raise AllocationFailure('Negative waiting time for '+a['name'])
        return max(0.,wait)

    def select_group1(self, task, version, preselected=None):
        """robotSelectionGroup1: earliest finish, recharge/wait fixed point."""
        finish, charged, remaining = self.information(task)
        needed, duration = self.tasks[task]['nr'], self.duration(task)
        pre = {a: remaining[a] < duration for a in finish}
        def end(a):
            return (charged[a] if pre[a] else finish[a])+duration
        ordered = sorted(finish, key=lambda a:(end(a),a))
        fixed = version in (6,12)
        selected = (self.rng.sample(ordered,needed) if version == 6 else
                    list(preselected) if version == 12 else ordered[:needed])
        if len(selected) != needed or not set(selected) <= set(finish):
            raise AllocationFailure('Preselected coalition is not flight-feasible')
        coalition_end = max(end(a) for a in selected)
        while True:
            self.checkpoint()
            new = dict(pre)
            for ai in selected:
                new[ai] = pre[ai] or (coalition_end > finish[ai]+remaining[ai] and
                                         self.agents[ai]['coordination_point'] == 0)
            if new == pre:
                break
            pre = new
            if not fixed:
                selected = sorted(finish,key=lambda a:(end(a),a))[:needed]
            updated = max(end(a) for a in selected)
            if updated == coalition_end:
                break
            coalition_end = updated
        waiting = sum(self.waiting(a,task,pre[a],coalition_end)+pre[a]*self.duration(1) for a in selected)
        return dict(selected=selected, pre=pre, end=coalition_end, waiting=waiting,
                    increment=max(0.,coalition_end-self.makespan()), group=1)

    def relay_pattern(self, task):
        """MATLAB 1090–1208: staggered work/recharge rows and trimming."""
        t = self.tasks[task]
        n, fragments, frequency = t['nc'], t['nf'], t['f']
        if frequency < 1:
            raise AllocationFailure('Invalid recharge frequency for '+t['name'])
        sequence = ([task]*frequency+[1]) * (n*math.ceil(fragments/(frequency+1)))
        pattern = [sequence[i:i+fragments] for i in range(n)]
        if any(len(row) != fragments for row in pattern):
            raise AllocationFailure('Relay pattern is shorter than the fragment horizon')
        for col in range(fragments):
            excess = sum(row[col] == task for row in pattern)-t['nr']
            if excess < 0:
                raise AllocationFailure('Relay pattern cannot cover the required coalition')
            for row in pattern:
                if excess == 0:
                    break
                if row[col] == task and ((col > 0 and row[col-1] == 1) or
                                        (col+1 < fragments and row[col+1] == 1)):
                    row[col] = 0
                    excess -= 1
            if excess:
                raise AllocationFailure('Relay pattern has excess coalition members')
        for row in pattern:
            for col in range(fragments):
                if row[col] == task:
                    break
                if row[col] == 1:
                    row[col] = 0
        pattern.sort(key=lambda row:-sum(v != 0 for v in row))
        for row in pattern:
            for col in range(fragments-1,-1,-1):
                if row[col] == task:
                    break
                if row[col] == 1:
                    row[col] = 0
        return [row for row in pattern if any(row)]

    def select_group2(self, task, version, preselected=None):
        finish, charged, remaining = self.information(task)
        ordered = sorted(finish,key=lambda a:(finish[a],a))
        pattern = self.relay_pattern(task)
        count = len(pattern)
        if len(ordered) < count:
            raise AllocationFailure('Not enough relay robots for '+self.tasks[task]['name'])
        duration, after_recharge = [], []
        for i,row in enumerate(pattern):
            first = row.index(task)
            duration.append((len(row)-first)*self.duration(task))
            rest = next((j for j in range(first,len(row)) if row[j] in (0,1)),None)
            after_recharge.append((0. if rest is None else (len(row)-rest)*self.duration(task))
                                  - self.travel[ordered[i],1,task])
        if version == 6:
            selected = [ordered[i] for i in sorted(self.rng.sample(range(len(ordered)),count))]
            # Source v6 groups rows by first working fragment (only 1..4).
            # Reject its unhandled case rather than silently dropping rows.
            groups = {}
            for i,row in enumerate(pattern):
                first = row.index(task)
                if first >= 4:
                    raise AllocationFailure('Original v6 row randomization supports first work fragments 1..4 only')
                groups.setdefault(first,[]).append(i)
            permutation = []
            for first in sorted(groups):
                self.rng.shuffle(groups[first])
                permutation.extend(groups[first])
            pattern = [pattern[i] for i in permutation]
            duration = [duration[i] for i in permutation]
            after_recharge = [after_recharge[i] for i in permutation]
        elif version == 12:
            selected = list(preselected)[:count]
        else:
            selected = ordered[:count]
        if len(selected) != count or not set(selected) <= set(finish):
            raise AllocationFailure('Preselected relay coalition is not flight-feasible')
        pre = {a:remaining[a] < duration[i]-after_recharge[i] for i,a in enumerate(selected)}
        def end():
            return max((charged[a] if pre[a] else finish[a])+duration[i] for i,a in enumerate(selected))
        plan_end = end()
        while True:
            self.checkpoint()
            new = {a:pre[a] or (plan_end-after_recharge[i] > finish[a]+remaining[a] and
                                  self.agents[a]['coordination_point'] == 0) for i,a in enumerate(selected)}
            if new == pre:
                break
            pre = new
            updated = end()
            if updated == plan_end:
                break
            plan_end = updated
        init = plan_end-self.tasks[task]['nf']*self.duration(task)
        waiting = sum(self.waiting(a,task,pre[a],init+(pattern[i].index(task)+1)*self.duration(task))
                      + pre[a]*self.duration(1) for i,a in enumerate(selected))
        return dict(selected=selected,pre=pre,end=plan_end,waiting=waiting,
                    increment=max(0.,plan_end-self.makespan()),group=2,pattern=pattern)

    def recompute(self, ai, start=1, stop=None):
        a = self.agents[ai]
        stop = len(a['queue']) if stop is None else stop
        for s in range(start,stop):
            self.checkpoint()
            delay = self.delay(ai,s)
            a['tfin_s'][s] = a['tfin_s'][s-1]+delay+a['Td_s'][s]+a['Tw_s'][s]+a['Te_s'][s]
            used = a['Td_s'][s] if a['queue'][s] == 1 else delay+a['Td_s'][s]+a['Tw_s'][s]+a['Te_s'][s]
            a['ac_Ft_s'][s] = used+(a['ac_Ft_s'][s-1] if a['queue'][s-1] != 1 else 0.)

    def append(self, ai, task, wait=0., group=1):
        a = self.agents[ai]
        slot = len(a['queue'])
        if task != 1 and a['coordination_point']:
            cp = a['coordination_point']
            a['Tw_s'][cp] = wait
            wait = 0.
            self.recompute(ai,cp,slot)
        previous = a['queue'][-1]
        a['queue'].append(task)
        for key,value in [('Td_s',self.travel[ai,task,previous]),('Tw_s',wait),
                          ('Te_s',self.duration(task)),('tfin_s',0.),('ac_Ft_s',0.)]:
            if len(a[key]) <= slot:
                a[key].append(value)
            else:
                a[key][slot] = value
        if task == 1:
            a['coordination_point'] = slot
        elif self.tasks[task]['nr'] > 1 or group == 2:
            a['coordination_point'] = 0
        self.recompute(ai,slot,slot+1)
        if a['ac_Ft_s'][slot] > a['Ft']-a['Ft_saf']+TOL:
            raise AllocationFailure('Insufficient flight time while allocating '+self.tasks[task]['name'])
        return slot

    def commit(self, task, selection):
        selected, pre = selection['selected'], selection['pre']
        if selection['group'] == 1:
            slots = []
            for ai in selected:
                wait = self.waiting(ai,task,pre[ai],selection['end'])
                if pre[ai]:
                    self.append(ai,1)
                slots.append((ai,self.append(ai,task,wait)))
            self.synchs.extend((a,s,b,t) for a,s in slots for b,t in slots if a != b)
        else:
            pattern = selection['pattern']
            slotmap = {}
            step = self.duration(task)
            init = selection['end']-self.tasks[task]['nf']*step
            for i,ai in enumerate(selected):
                recharge = pre[ai]
                for col,value in enumerate(pattern[i]):
                    self.checkpoint()
                    if value == 1:
                        recharge = True
                    elif value:
                        wait = self.waiting(ai,task,recharge,init+(col+1)*step)
                        if recharge:
                            self.append(ai,1,group=2)
                            recharge = False
                        slotmap[i,col] = self.append(ai,task,wait,group=2)
            for col in range(self.tasks[task]['nf']):
                active = [i for i,row in enumerate(pattern) if row[col] == task]
                for i in active:
                    for j in active:
                        if i != j:
                            self.synchs.append((selected[i],slotmap[i,col],selected[j],slotmap[j,col]))
                if col+1 < self.tasks[task]['nf']:
                    following = [i for i,row in enumerate(pattern) if row[col+1] == task]
                    for i,j in zip(active,following):
                        self.relays.append((selected[i],slotmap[i,col],selected[j],slotmap[j,col+1]))

    def static_order(self, version, groups):
        """v4/v6 random order; v12 weighted order and robot buffet."""
        max_deadline = max(t['tmax'] for t in self.tasks[1:])
        max_duration = max(t['Te'] for t in self.tasks[1:])
        max_fragments = max(t['nf'] for t in self.tasks[1:])
        def reward(ti):
            t = self.tasks[ti]
            return (.5*t['tmax']/max_deadline + max_duration/t['Te'] + .5*t['nf']/max_fragments
                    + .5*t['N']/self.A + t['N']/t['nc'])
        order = [(ti,groups[ti]) for ti in sorted(groups,key=lambda ti:(reward(ti),ti))
                 for _ in range(self.tasks[ti]['nf'] if groups[ti] == 1 else 1)]
        if version in (4,6):
            # Upstream first orders group 1 and group 2 before randomizing.
            order.sort(key=lambda x:(x[1],reward(x[0]),x[0]))
            self.rng.shuffle(order)
        stations = None
        if version == 12:
            remaining = [self.tasks[ti]['nr'] if group == 1 else self.tasks[ti]['nc'] for ti,group in order]
            stations = [[] for _ in order]
            turns, idle = 0, 0
            while any(remaining):
                self.checkpoint()
                ai = turns % self.A + 1
                a = self.agents[ai]
                capacity = a['Ft']-a['Ft_saf']
                progress = False
                for i,(ti,_) in enumerate(order):
                    if capacity <= 0 or not any(remaining):
                        break
                    if a['type'] in self.tasks[ti]['Hr'] and ai not in stations[i] and remaining[i]:
                        if capacity <= self.duration(ti):
                            break
                        capacity -= self.duration(ti)
                        remaining[i] -= 1
                        stations[i].append(ai)
                        progress = True
                idle = 0 if progress else idle+1
                if idle >= self.A:
                    raise AllocationFailure('Buffet allocation cannot make progress')
                turns += 1
        return order, stations

    def solve(self, version=9):
        if version not in (4,6,9,12,13):
            raise ValueError('Python port supports versions 4, 6, 9, 12 and internal replanning 13')
        for a in self.agents[1:]:
            if version != 13:
                a.update(queue=[0],Td_s=[0.],Tw_s=[0.],Te_s=[0.],tfin_s=[0.],ac_Ft_s=[a['Ft_0']])
            a['coordination_point'] = 0
        groups = {ti:2 if t['Relayability'] and t['nf'] != 1 else 1 for ti,t in enumerate(self.tasks[2:],2)}
        remaining = {ti:self.tasks[ti]['nf'] for ti in groups}
        if version == 13:
            for ai,a in enumerate(self.agents[1:],1):
                first = next((s for s in range(1,len(a['queue'])) if not a['executed_flag_s'][s]),len(a['queue']))
                for ti in a['queue'][1:first]:
                    if ti in remaining:
                        remaining[ti] -= 1/self.tasks[ti]['nr'] if groups[ti] == 1 else self.tasks[ti]['nf']
                a['queue'] = a['queue'][:first]
            groups = {ti:g for ti,g in groups.items() if remaining[ti] > TOL}
        if version in (4,6,12):
            order,stations = self.static_order(version,groups)
            for i,(ti,group) in enumerate(order):
                self.checkpoint()
                select = self.select_group1 if group == 1 else self.select_group2
                self.commit(ti,select(ti,version,None if stations is None else stations[i]))
                self.order.append(ti)
        else:
            while groups:
                self.checkpoint()
                candidates = []
                task_order = list(groups)
                self.rng.shuffle(task_order)
                for ti in task_order:
                    self.checkpoint()
                    task = self.tasks[ti]
                    selection = (self.select_group1 if groups[ti] == 1 else self.select_group2)(ti,version)
                    finish,_,_ = self.information(ti)
                    distances = sorted(self.travel[a,ti,self.agents[a]['queue'][-1]] for a in finish)
                    distance = (sum(distances[:task['nr']])/task['nr'] if groups[ti] == 1
                                else sum(distances)/task['nc'])
                    reward = (float(task['tmax'] < self.makespan()+1.55*remaining[ti]*self.duration(ti)),
                              inverse(selection['increment']),inverse(selection['waiting']),
                              remaining[ti]*self.duration(ti),task['nr']/task['nc'],inverse(distance))
                    candidates.append((reward,ti,selection))
                _,ti,selection = max(candidates,key=lambda x:x[0])
                self.commit(ti,selection)
                self.order.append(ti)
                remaining[ti] -= 1 if groups[ti] == 1 else remaining[ti]
                if remaining[ti] < TOL:
                    del groups[ti]
        return self

    def export(self):
        agents = deepcopy(self.agents[1:])
        for a in agents:
            size = len(a['queue'])
            for key in ('Td_s','Tw_s','Te_s','delay_s','executed_flag_s'):
                if key in a:
                    a[key] = a[key][1:size]+[0]*(size-1-len(a[key][1:size]))
            for key in ('tfin_s','ac_Ft_s'):
                a[key] = a[key][:size]
        return dict(agents=agents,tasks=deepcopy(self.tasks[1:]),synchronizations=columns(self.synchs),
                    relays=columns(self.relays),allocation_order=list(self.order))


def allocate(data, version=9, seed=0, seconds=60):
    return Allocator(data,seed,seconds).solve(version)
