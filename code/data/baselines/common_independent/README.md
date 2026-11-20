# 공통 입력: 독립 작업 2개

두 작업은 각각 2초·3초가 걸리고, 선후관계·자원 충돌 없이 병행할 수 있다. 목표는 두 작업을 모두 6초 안에 완료하는 것이다. 최단 makespan은 3초다.

`domain.pddl`·`problem.pddl`·`config.json`을 모든 baseline에 **그대로** 전달한다. MRTA의 제한된 독립 작업 변환도 받을 수 있는 연결 확인용 예제이며, 연구 성능 평가용 벤치마크는 아니다. MRTA도 Python 표준 라이브러리로 실행된다.

```bash
python3 code/tools/compare_baselines.py --instance baselines/common_independent --search-time 1 --iterations 3000
```
