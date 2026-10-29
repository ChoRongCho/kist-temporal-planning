from dataclasses import dataclass
import math


def finite(value, name, positive=False):
    if isinstance(value, bool) or not isinstance(value, (int,float)) or not math.isfinite(value):
        raise ValueError(name+" must be finite")
    if positive and value <= 0:
        raise ValueError(name+" must be positive")
    return float(value)


def point(value):
    if not isinstance(value,list) or len(value)!=2:
        raise ValueError("Positions must be [x,y]")
    return tuple(finite(v,"position") for v in value)


@dataclass(frozen=True)
class Robot:
    name: str
    kind: str
    position: tuple
    speed: float = 1.0
    active: bool = True


@dataclass(frozen=True)
class Task:
    proposition: str
    position: tuple
    requirements: tuple
    enabled: bool = True


@dataclass(frozen=True)
class Configuration:
    positions: tuple
    ready: tuple


@dataclass(frozen=True)
class Automaton:
    kind: str
    states: tuple
    initial: tuple
    accepting: frozenset
    alphabet: frozenset
    edges: tuple

    def next(self, state, label):
        if label not in self.alphabet:
            return ()
        return tuple(dict.fromkeys(target for source,target,labels in self.edges
                                   if source==state and label in labels))

    @classmethod
    def from_dict(cls,data,kind):
        if not isinstance(data,dict) or data.get("kind")!=kind:
            raise ValueError("Expected explicit "+kind+" automaton")
        if set(data)-{"kind","states","initial","accepting","alphabet","transitions","description"}:
            raise ValueError("Unknown automaton fields; LTL strings are not compiled implicitly")
        arrays={}
        for key in ["states","initial","accepting","alphabet"]:
            values=data.get(key)
            if not isinstance(values,list) or any(not isinstance(x,str) or not x for x in values) or len(set(values))!=len(values):
                raise ValueError("Automaton "+key+" must be distinct nonempty strings")
            arrays[key]=values
        states=set(arrays["states"])
        if not states or not arrays["initial"] or not arrays["alphabet"]:
            raise ValueError("Automaton requires states, initial states and an alphabet")
        if not set(arrays["initial"]+arrays["accepting"])<=states:
            raise ValueError("Unknown initial/accepting state")
        alphabet=frozenset(arrays["alphabet"])
        transitions=data.get("transitions")
        if not isinstance(transitions,list):
            raise ValueError("Automaton transitions must be a list")
        edges=[]
        for edge in transitions:
            if not isinstance(edge,dict) or set(edge)!={"from","to","on"}:
                raise ValueError("Transitions require from/to/on")
            labels=edge["on"]
            if labels=="*":
                labels=list(alphabet)
            if not isinstance(labels,list) or not labels or any(not isinstance(x,str) for x in labels) or not set(labels)<=alphabet:
                raise ValueError("Transition on must be labels in its alphabet, or '*'")
            if edge["from"] not in states or edge["to"] not in states:
                raise ValueError("Unknown automaton state in transition")
            edges.append((edge["from"],edge["to"],frozenset(labels)))
        return cls(kind,tuple(arrays["states"]),tuple(arrays["initial"]),frozenset(arrays["accepting"]),alphabet,tuple(edges))


@dataclass(frozen=True)
class Problem:
    robots: tuple
    tasks: tuple
    global_automaton: Automaton

    def initial_configuration(self):
        return Configuration(tuple(r.position for r in self.robots),tuple(0.0 for r in self.robots))

    def task(self,label):
        return next(t for t in self.tasks if t.proposition==label)


def load_problem(data):
    if not isinstance(data,dict) or data.get("format")!="pdts-ipdts-1":
        raise ValueError("Expected pdts-ipdts-1 ATS input; symbolic PDDL is a different execution model")
    if set(data)-{"format","name","robots","tasks","global","events","execution_steps","description"}:
        raise ValueError("Unknown scenario fields; durations, deadlines and stochastic effects are not implicit")
    robots=[]
    for r in data.get("robots",[]):
        if not isinstance(r,dict) or set(r)-{"name","type","position","speed","active"}:
            raise ValueError("Unknown robot fields")
        for field in ["name","type"]:
            if not isinstance(r.get(field),str) or not r[field]:
                raise ValueError("Robots need name and type")
        if not isinstance(r.get("active",True),bool):
            raise ValueError("active must be Boolean")
        robots.append(Robot(r["name"],r["type"],point(r["position"]),finite(r.get("speed",1),"speed",True),r.get("active",True)))
    if not robots or len({r.name for r in robots})!=len(robots):
        raise ValueError("Require robots with unique names")
    types={r.kind for r in robots}
    tasks=[]
    for t in data.get("tasks",[]):
        if not isinstance(t,dict) or set(t)-{"proposition","position","requirements","enabled"}:
            raise ValueError("Unknown task fields")
        label=t.get("proposition")
        requirements=t.get("requirements")
        if not isinstance(label,str) or not label or not isinstance(requirements,dict) or not requirements:
            raise ValueError("Tasks need proposition and requirements")
        if not set(requirements)<=types:
            raise ValueError("Task requires an unknown robot type")
        if any(isinstance(v,bool) or not isinstance(v,int) or v<0 for v in requirements.values()) or not sum(requirements.values()):
            raise ValueError("Task requirements must be nonnegative integer counts with a nonzero total")
        if not isinstance(t.get("enabled",True),bool):
            raise ValueError("enabled must be Boolean")
        tasks.append(Task(label,point(t["position"]),tuple(sorted(requirements.items())),t.get("enabled",True)))
    if not tasks or len({t.proposition for t in tasks})!=len(tasks):
        raise ValueError("Require tasks with unique propositions")
    automaton=Automaton.from_dict(data["global"],"buchi")
    if not automaton.alphabet<={t.proposition for t in tasks}:
        raise ValueError("Automaton refers to undefined tasks")
    return Problem(tuple(robots),tuple(tasks),automaton)
