"""FO execution representation adapter for the unchanged GitHub C_MCTS.

The original UP runtime assumes integer STN distances (.numerator). Keep its
network in exact compiler units, expose seconds to MCTS/PTRPG, and apply the same 1ms
endpoint separation and zero-time calendar initialization as native FO input.
No source MCTS, MDP, PTRPG, UCT or backup function is replaced. Fractions are
retained through interval selection/fixing; only reporting converts to float.
"""
from dataclasses import dataclass
from fractions import Fraction
from types import SimpleNamespace


@dataclass(frozen=True)
class DurationValue:
    ticks: int
    scale: int
    @property
    def type(self):return SimpleNamespace(lower_bound=self.ticks,upper_bound=self.ticks)
    def int_constant_value(self):return self.ticks/self.scale


@dataclass(frozen=True)
class SecondsDuration:
    ticks: int
    scale: int
    @property
    def lower(self):return DurationValue(self.ticks,self.scale)
    @property
    def upper(self):return self.lower


def python_session(finite,reference):
    from tests.support.reference_support import PythonPlanner
    up=reference[0];scale=finite.scale;gap=Fraction(scale,1000)
    Base=up.plans.stn.STNPlan
    Node=up.plans.stn.STNPlanNode
    Kind=up.model.timing.TimepointKind
    start_plan=Node(Kind.GLOBAL_START);end_plan=Node(Kind.GLOBAL_END)

    class FOSecondsSTN(Base):
        def clone(self):
            result=FOSecondsSTN([],environment=self._environment,_stn=self._stn.copy_stn())
            result._potential_end_actions=self._potential_end_actions.copy()
            return result
        def add_deadline(self,value):
            self._stn.insert_interval(start_plan,end_plan,right_bound=Fraction(finite.exact_deadline))
        def get_current_end_time(self):return float(self._stn.get_stn_model(end_plan))/scale
        def get_current_time(self,node):return self._stn.get_stn_model(node)/scale
        def get_legal_interval(self,node):
            return (self.get_current_time(node),self._stn.calculate_shortest_path(start_plan,node)/scale)
        def get_lower_bound_potential_end_action(self):
            return {n.action_instance.action:float(self.get_current_time(n)) for n in self._potential_end_actions}
        def get_upper_bound_node(self,node):return float(self._stn.calculate_shortest_path(start_plan,node))/scale
        def fix_action_time(self,node,value):
            value=Fraction(value)*scale
            self._stn.insert_interval(start_plan,node,left_bound=value,right_bound=value)
        def add_constrains_to_previous_chosen_action(self,constraints):
            for previous,lower,upper,node in constraints:
                if node in self._potential_end_actions:self._potential_end_actions.pop(node)
                self._stn.remove_endPlan_constraint(previous,end_plan)
                self._stn.insert_interval(node,end_plan,left_bound=Fraction(0))
                self._stn.insert_interval(previous,node,left_bound=max(gap,lower or 0),right_bound=upper)
                for pending in self._potential_end_actions:
                    self._stn.insert_interval(node,pending,left_bound=gap)
        def add_end_action_constrains(self,constraints):
            for _,node in constraints:
                self._potential_end_actions.pop(node)
                self._stn.insert_interval(node,end_plan,left_bound=Fraction(0))
                for pending in self._potential_end_actions:
                    self._stn.insert_interval(node,pending,left_bound=gap)

    problem=finite.converted
    for action in problem.actions:
        if type(action).__name__=='InstantaneousStartAction':
            ticks=action.duration.lower.int_constant_value()
            action._duration=SecondsDuration(ticks,scale)
    problem._deadline=finite.physical.horizon
    def create_stn(mdp):
        stn=FOSecondsSTN([],environment=mdp.problem.environment);stn.add_deadline(mdp.deadline());return stn
    def reported(value):
        if isinstance(value,Fraction):return float(value)
        if isinstance(value,list):return [reported(v) for v in value]
        if isinstance(value,dict):return {k:reported(v) for k,v in value.items()}
        return value
    class FOPlanner(PythonPlanner):
        def snapshot(self,*args,**kwargs):return reported(super().snapshot(*args,**kwargs))
        def decide(self,*args,**kwargs):return reported(super().decide(*args,**kwargs))
    session=FOPlanner(problem,(*reference[:4],create_stn,reference[5]))
    for variant in finite.variants:
        if variant.calendar:
            action=next(a for a in session.actions if a.name=='start_'+variant.name)
            _,session.state,_=session.mdp.step(session.state,action)
            node=reference[5](session.stn,action,None)
            session.stn.fix_action_time(node,0)
    if any(v.calendar for v in finite.variants):session.previous=start_plan
    return session
