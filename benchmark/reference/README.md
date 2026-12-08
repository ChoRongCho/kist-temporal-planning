# 벤치마크 보관본

`07_barman_mdp`와 `08_cafe_mdp`는 초기 양팔 환경 정의다. `cafe_stir_offline`, `cafe_stir_mdp`, `cafe_stir_pomdp`에는 2026-12-02 실험에 사용한 젓기·냅킨 모델의 p1–p3이 있다. 현재 Cafe의 세 단계는 쟁반 서빙 문제를 사용한다. [현재 Cafe MDP](../02_mdp/04_cafe/README.md)

`barman_ipc_offline`에는 이전 두 손 계량 모델의 p1–p3이 있다. [보관본 실행 방법](barman_ipc_offline/README.md)

활성 실험은 [offline·mdp·pomdp](../README.md) 세 단계로 관리한다. 이 보관본은 `python3 code/tools/run_mdp_env.py --domain <domain.yaml> --problem <pN.yaml>`로 환경 검사·재생할 수 있다.
