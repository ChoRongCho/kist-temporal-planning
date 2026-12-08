"""Compile upstream pure Boolean-state callbacks into exhaustive guarded tables.

Only input compilation calls Python callbacks. Native MDP transitions and sampled
PTRPG evaluations select these rows and outcomes entirely in C++. Branches are
discovered from actual membership queries, not inferred from declared outputs.
"""
from types import SimpleNamespace


class NeedFact(Exception):
    def __init__(self,fact):self.fact=fact


class Membership:
    def __init__(self,assignment):self.assignment=assignment
    def __contains__(self,fact):
        if fact not in self.assignment:raise NeedFact(fact)
        return self.assignment[fact]
    def __iter__(self):
        raise ValueError('Probability callbacks must query Boolean membership; iteration over the entire state is not a finite membership expression')


def compile_probability(effect,index,max_cases=65536):
    rows=[]
    def visit(assignment):
        if len(rows)>=max_cases:raise ValueError('Probability callback partition exceeds the input compilation limit')
        try:
            result=effect.probability_function(SimpleNamespace(predicates=Membership(assignment)),None)
        except NeedFact as branch:
            if branch.fact not in index:raise ValueError(f'Callback reads an undeclared fluent: {branch.fact}')
            for value in (False,True):visit({**assignment,branch.fact:value})
            return
        outcomes=[]
        for probability,values in (result or {}).items():
            unknown=set(values)-set(index)
            if unknown:raise ValueError(f'Callback writes undeclared fluents: {unknown}')
            outcomes.append((float(probability),[f for f,v in values.items() if v],
                             [f for f,v in values.items() if not v]))
        rows.append(([f for f,v in assignment.items() if v],
                     [f for f,v in assignment.items() if not v],outcomes))
    visit({})
    return rows
