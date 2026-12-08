Boost 1.86.0의 `cpp_rational` 및 빌드에 필요한 헤더 부분집합이다.

Python `fractions.Fraction`과 같은 임의 정밀도 유리수 계산에 사용한다.
런타임에 Python을 호출하거나 밀리초 격자·숫자 상한을 두지 않는다.
빌드 시 네트워크 다운로드나 시스템 Boost 설치가 필요하지 않다.

공식 배포본과 SHA-256은 `manifest.json`, 라이선스는 `LICENSE_1_0.txt`를 따른다.
원본 헤더의 저작권 고지를 보존했다. 헤더 의존성은 Linux의 Zig/libc++로
수집했으며 다른 컴파일러 선택을 위해 Boost config/predef 헤더도 포함했다.
