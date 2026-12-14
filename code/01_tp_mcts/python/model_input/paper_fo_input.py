"""보관된 논문 벤치마크의 사전 컴파일된 C++ 입력을 읽는다."""

import hashlib
import json


def source_paths(folder, instance):
    problem = folder / "instance" / f"{instance}.pddl"
    return folder / "domain.pddl", problem, problem.with_suffix(".config.json")


# 입력 파일의 해시를 확인하고, 이번 실행의 discount를 헤더에 반영한다.
def read_native_model(paths, discount):
    native_path = paths[1].with_suffix(".native.json")
    model = json.loads(native_path.read_text(encoding="utf-8"))
    source_hashes = {str(path): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths}
    if model["source_sha256"] != {path.name: source_hashes[str(path)] for path in paths}:
        raise ValueError(f"Native model is stale: {native_path}. Regenerate it with export_paper_fo --native-only.")

    header, _, body = model["payload"].partition("\n")
    fields = header.split(" ", 5)
    if len(fields) != 6 or fields[0] != "TPMCTS4":
        raise ValueError(f"Unsupported native model header: {native_path}")
    fields[4] = str(discount)
    payload = " ".join(fields) + "\n" + body
    return model, payload, source_hashes
