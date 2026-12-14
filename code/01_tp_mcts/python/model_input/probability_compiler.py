"""Boolean 상태를 읽는 확률 효과 함수를 조건별 outcome 표로 변환한다.

입력 변환에서 확률 효과 함수가 실제로 조회하는 fact를 따라 조건을 분기한다.
모델을 적재한 뒤에는 C++의 상태 전이와 PTRPG 평가가 이 표에서 outcome을 뽑는다.
"""

from types import SimpleNamespace


class NeedFact(Exception):
    def __init__(self, fact):
        self.fact = fact


class Membership:
    def __init__(self, assignment):
        self.assignment = assignment

    def __contains__(self, fact):
        if fact not in self.assignment:
            raise NeedFact(fact)
        return self.assignment[fact]

    def __iter__(self):
        raise ValueError(
            "Probability callbacks must query Boolean membership; iteration over the entire state is not a finite membership expression"
        )


def compile_probability(effect, index, max_cases=65536):
    rows = []

    # 아직 정하지 않은 fact를 확률 함수가 읽으면 참과 거짓으로 나누어 조건표를 완성한다.
    def visit(assignment):
        if len(rows) >= max_cases:
            raise ValueError(
                "Probability callback partition exceeds the input compilation limit"
            )
        try:
            result = effect.probability_function(
                SimpleNamespace(predicates=Membership(assignment)), None
            )
        except NeedFact as branch:
            if branch.fact not in index:
                raise ValueError(f"Callback reads an undeclared fluent: {branch.fact}")
            for value in (False, True):
                visit({**assignment, branch.fact: value})
            return
        outcomes = []
        for probability, values in (result or {}).items():
            unknown = set(values) - set(index)
            if unknown:
                raise ValueError(f"Callback writes undeclared fluents: {unknown}")
            outcomes.append(
                (
                    float(probability),
                    [f for f, v in values.items() if v],
                    [f for f, v in values.items() if not v],
                )
            )
        rows.append(
            (
                [f for f, v in assignment.items() if v],
                [f for f, v in assignment.items() if not v],
                outcomes,
            )
        )

    visit({})
    return rows
