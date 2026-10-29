"""Python interpretation of planRepair.m, including coordination propagation.

See upstream/src/planRepair.m at the pinned commit. Edge remapping is returned
with the plan: the MATLAB function changes these locally but does not return
them, leaving its caller with stale slot references after queue reordering.
"""
from .allocator import TOL, AllocationFailure


def connected(seed, edges):
    result = set(seed)
    while True:
        previous = len(result)
        for a,s,b,t in edges:
            if (a,s) in result or (b,t) in result:
                result.update(((a,s),(b,t)))
        if len(result) == previous:
            return result


def move_to_end(ctx, ai, slot):
    a = ctx.agents[ai]
    last = len(a['queue'])-1
    # Keep each moved job's saved completion/battery anchors attached to it.
    # Upstream moves only queue/Td/Tw/Te/flags; its later frozen-time formula
    # can then read another job's finish and create a negative delay.
    for key in ('queue','Td_s','Tw_s','Te_s','executed_flag_s','tfin_s','ac_Ft_s'):
        values = a[key]
        values.append(values.pop(slot))
    def remap(edge):
        values = list(edge)
        for i in (0,2):
            if values[i] == ai:
                old = values[i+1]
                values[i+1] = last if old == slot else old-1 if old > slot else old
        return tuple(values)
    ctx.synchs = [remap(e) for e in ctx.synchs]
    ctx.relays = [remap(e) for e in ctx.relays]


class Coordinator:
    def __init__(self, ctx):
        self.ctx = ctx
        self.synchs, self.relays = set(ctx.synchs), set(ctx.relays)
        self.done_synchs, self.done_relays = set(), set()
        slots = sum(len(a['queue'])-1 for a in ctx.agents[1:])
        self.limit = max(100,10*slots*(len(self.synchs)+len(self.relays)+1))
        self.operations = 0
        self.failed = False

    def recompute(self):
        for a in range(1,self.ctx.A+1):
            self.ctx.recompute(a)

    def kinds(self, pair, synch=None, relay=None):
        synch = self.synchs if synch is None else synch
        relay = self.relays if relay is None else relay
        return (int(any(e[:2] == pair for e in synch)) +
                10*int(any(e[:2] == pair for e in relay)) +
                100*int(any(e[2:] == pair for e in relay)))

    def difference(self, pair, other, kind):
        a,s = pair
        b,t = other
        left, right = self.ctx.agents[a], self.ctx.agents[b]
        if kind % 10:
            return left['tfin_s'][s]-right['tfin_s'][t]
        if kind == 10:
            return left['tfin_s'][s]-(right['tfin_s'][t]-right['Te_s'][t])
        return right['tfin_s'][t]-(left['tfin_s'][s]-left['Te_s'][s])

    def coordinate(self, pair, depth=0):
        ctx = self.ctx
        seen = set()
        while not self.failed:
            ctx.checkpoint()
            self.operations += 1
            if self.operations > self.limit or depth > 200 or pair in seen:
                self.failed = True
                return
            seen.add(pair)
            kind = self.kinds(pair)
            if not kind:
                return
            if kind % 10:
                others = [e[2:] for e in self.synchs if e[:2] == pair]
            elif kind == 10:
                others = [e[2:] for e in self.relays if e[:2] == pair]
            else:
                others = [e[:2] for e in self.relays if e[2:] == pair]
            other = min(others,key=lambda p:(p[1],p[0]))
            a,s = pair
            b,t = other
            first = t
            if a != b:
                endpoints = {p for edge in self.synchs|self.relays for p in (edge[:2],edge[2:])}
                first = min((i for i in range(1,t+1) if (b,i) in endpoints), default=t)
            if first != t:
                pair = (b,first)
                continue
            delta = self.difference(pair,other,kind)
            wait = abs(delta)
            if wait < TOL:
                waiting_pair = pair
            elif (delta < 0) == bool(kind % 10 or kind == 10):
                waiting_pair = pair
            else:
                waiting_pair = other
            aw,sw = waiting_pair
            if wait >= TOL:
                agent = ctx.agents[aw]
                recharge = next((i for i in range(sw-1,0,-1) if agent['queue'][i] == 1),None)
                conflict = False
                if recharge is not None:
                    conflict = any((x == aw and recharge < y < sw)
                                   for edge in ctx.synchs+ctx.relays for x,y in (edge[:2],edge[2:]))
                target = recharge if recharge is not None and not conflict and not agent['executed_flag_s'][recharge] else sw
                agent['Tw_s'][target] += wait
            self.recompute()
            edge = (*pair,*other) if kind % 10 or kind == 10 else (*other,*pair)
            if kind % 10:
                reverse = (*other,*pair)
                self.synchs.difference_update((edge,reverse))
            else:
                self.relays.discard(edge)
            # MATLAB coordinateAgain revisits earlier coordination constraints
            # on the changed slot and all later slots of its robot.
            affected = sorted({p for e in self.done_synchs|self.done_relays for p in (e[:2],e[2:])
                               if p[0] == aw and p[1] >= sw}, key=lambda p:p[1])
            for old_pair in affected:
                old_edges = [e for e in self.done_synchs if e[:2] == old_pair]
                old_edges += [e for e in self.done_relays if e[:2] == old_pair or e[2:] == old_pair]
                for old_edge in sorted(old_edges,key=lambda e:(e[3],e[2])):
                    is_synch = old_edge in self.done_synchs
                    if is_synch:
                        old_other, old_kind = old_edge[2:], 1
                    elif old_edge[:2] == old_pair:
                        old_other, old_kind = old_edge[2:], 10
                    else:
                        old_other, old_kind = old_edge[:2], 100
                    if abs(self.difference(old_pair,old_other,old_kind)) > TOL:
                        if is_synch:
                            reverse = (*old_edge[2:],*old_edge[:2])
                            self.done_synchs.difference_update((old_edge,reverse))
                            self.synchs.update((old_edge,reverse))
                        else:
                            self.done_relays.discard(old_edge)
                            self.relays.add(old_edge)
                        self.coordinate(old_pair,depth+1)
                        if self.failed:
                            return
            if abs(self.difference(pair,other,kind)) > TOL:
                self.failed = True
                return
            if kind % 10:
                self.done_synchs.update((edge,(*other,*pair)))
            else:
                self.done_relays.add(edge)
            return

    def run(self):
        while (self.synchs or self.relays) and not self.failed:
            self.ctx.checkpoint()
            endpoints = {e[:2] for e in self.synchs|self.relays}|{e[2:] for e in self.relays}
            pair = min(endpoints,key=lambda p:(p[1],p[0]))
            self.coordinate(pair)
        return not self.failed


def repair(ctx, delay):
    """Apply [seconds, 1-based robot, 1-based slot], matching planRepair flow."""
    seconds, robot, slot = delay
    if robot != int(robot) or slot != int(slot):
        raise ValueError('Robot and slot indices must be integers')
    robot, slot = int(robot), int(slot)
    if seconds < 0 or not 1 <= robot <= ctx.A or not 1 <= slot < len(ctx.agents[robot]['queue']):
        raise ValueError('Delay refers to a missing robot or allocated slot')
    ctx.checkpoint()
    delayed_finish = ctx.agents[robot]['tfin_s'][slot]+seconds
    edges = ctx.synchs+ctx.relays
    delayed = {(robot,slot)}
    while True:
        ctx.checkpoint()
        previous = len(delayed)
        delayed = connected(delayed,edges)
        delayed.update((a,t) for a,s in list(delayed) for t in range(s+1,len(ctx.agents[a]['queue'])))
        if len(delayed) == previous:
            break
    for ai,a in enumerate(ctx.agents[1:],1):
        a['executed_flag_s'] = [False]*len(a['queue'])
        a['delay_s'] = [0.]*len(a['queue'])
        first = min((s for b,s in delayed if b == ai),default=None)
        if first is not None:
            a['delay_s'][first] = seconds
        ctx.recompute(ai)
    processed = set()
    for ai,a in enumerate(ctx.agents[1:],1):
        for s in range(1,len(a['queue'])):
            ctx.checkpoint()
            if (ai,s) in processed:
                continue
            block = connected({(ai,s)},edges)
            init = min(ctx.agents[b]['tfin_s'][t-1] for b,t in block)
            battery_ok = True
            for b in sorted({b for b,_ in block}):
                maximum = max(t for a2,t in block if a2 == b)
                for t in range(1,maximum+1):
                    if (ai,s) in delayed and ctx.agents[b]['ac_Ft_s'][t] > ctx.agents[b]['Ft']-ctx.agents[b]['Ft_saf']:
                        battery_ok = False
                        processed.update((b,u) for u in range(t,len(ctx.agents[b]['queue'])))
                        break
            if battery_ok and init < delayed_finish:
                for b,t in block:
                    ctx.agents[b]['executed_flag_s'][t] = True
            processed.update(block)
    # Freeze executed/in-progress blocks, moving unstarted work behind them.
    for ai,a in enumerate(ctx.agents[1:],1):
        position = 1
        for _ in range(1,len(a['queue'])):
            ctx.checkpoint()
            executed = a['executed_flag_s'][position]
            if not executed and a['queue'][position] == 1:
                executed = any(a['executed_flag_s'][position+1:])
                if executed:
                    a['executed_flag_s'][position] = True
            if executed:
                a['Td_s'][position] = ctx.travel[ai,a['queue'][position],a['queue'][position-1]]
                a['delay_s'][position] = (a['tfin_s'][position]-a['Te_s'][position]-a['Tw_s'][position]
                                          -a['Td_s'][position]-a['tfin_s'][position-1])
                if a['delay_s'][position] < -TOL:
                    raise AllocationFailure('Reordered travel cannot preserve the frozen slot finish time')
                position += 1
            else:
                move_to_end(ctx,ai,position)
        if position == len(a['delay_s']):
            a['delay_s'].append(0.)
        a['delay_s'][position] = max(0.,delayed_finish-a['tfin_s'][position-1])
        for s in range(position+1,len(a['queue'])):
            a['delay_s'][s] = 0.
        a['delay_s'] = [0. if abs(x) < TOL else x for x in a['delay_s']]
        for s in range(1,len(a['queue'])):
            a['Td_s'][s] = ctx.travel[ai,a['queue'][s],a['queue'][s-1]]
            if not a['executed_flag_s'][s]:
                a['Tw_s'][s] = 0.
        ctx.recompute(ai)
    if not battery_valid(ctx):
        return False
    coordinated = Coordinator(ctx).run()
    for ai in range(1,ctx.A+1):
        ctx.recompute(ai)
    return coordinated and battery_valid(ctx)


def battery_valid(ctx):
    return all(a['ac_Ft_s'][s] <= a['Ft']-a['Ft_saf']+TOL
               for a in ctx.agents[1:] for s in range(1,len(a['queue'])))
