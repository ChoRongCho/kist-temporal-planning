"""CPU limits and concurrent runs sharing a seed in the MDP batch."""
from contextlib import redirect_stdout
import io
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from run_mdp_batch import core_groups, cpu_quota, physical_cpu_ids, run_heuristic


class MdpBatchTest(unittest.TestCase):
    def test_whole_disjoint_groups_under_cap(self):
        cpus = list(range(8, 72))
        for width, expected in ((1, 20), (2, 10), (3, 6)):
            groups = core_groups(cpus, 20, width, None)
            self.assertEqual(len(groups), expected)
            selected = {cpu for group in groups for cpu in group}
            self.assertEqual(len(selected), expected * width)
            self.assertLessEqual(selected, set(cpus))
        with patch("run_mdp_batch.SystemRandom") as random:
            sample = random.return_value.sample
            sample.return_value = [68, 51, 23, 60]
            self.assertEqual(core_groups(cpus, 20, 2, 5), [(68, 51), (23, 60)])
            sample.assert_called_once_with(cpus, 4)
        with self.assertRaises(ValueError):
            core_groups(cpus[:1], 20, 2, None)

    def test_nested_cgroup_quotas(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            membership, mounts, base = root / "membership", root / "mountinfo", root / "cgroup"
            child = base / "batch"
            child.mkdir(parents=True)
            membership.write_text("0::/project/batch\n")
            mounts.write_text(f"10 9 0:1 /project {base} ro - cgroup2 cgroup rw\n")
            (base / "cpu.max").write_text("250000 100000")
            (child / "cpu.max").write_text("max 100000")
            self.assertEqual(cpu_quota(membership, mounts), 2)
            membership.write_text("3:cpu,cpuacct:/batch\n")
            mounts.write_text(f"10 9 0:1 / {base} ro - cgroup cgroup rw,cpu,cpuacct\n")
            (child / "cpu.cfs_quota_us").write_text("100000")
            (child / "cpu.cfs_period_us").write_text("100000")
            self.assertEqual(cpu_quota(membership, mounts), 1)

    def test_one_seed_runs_two_domains_concurrently_then_reuses_a_core(self):
        groups = core_groups(physical_cpu_ids(os.sched_getaffinity(0)), 2, 1, cpu_quota())
        if len(groups) < 2:
            self.skipTest("requires two available physical cores")
        inputs = [("a", "p1"), ("b", "p1"), ("a", "p2")]
        with tempfile.TemporaryDirectory() as directory, redirect_stdout(io.StringIO()):
            root = Path(directory)
            worker = root / "worker.py"
            worker.write_text("""
import json, os, sys, time
from pathlib import Path
def arg(name):
    return sys.argv[sys.argv.index(name) + 1]
domain, instance = arg('--benchmarks'), arg('--instances')
base = Path(arg('--output'))
out = base / domain / instance
out.mkdir()
start = time.monotonic()
(base / (domain + '-' + instance + '.started')).touch()
while len(list(base.glob('*.started'))) < 2:
    if time.monotonic() - start > 4:
        raise RuntimeError('The two domains did not run concurrently')
    time.sleep(0.01)
time.sleep(0.03)
report = dict(status='step_limit', cpu_ids=sorted(os.sched_getaffinity(0)), start=start, end=time.monotonic())
(out / 'result.json').write_text(json.dumps(report))
sys.exit(2)
""")
            self.assertTrue(run_heuristic([sys.executable, str(worker)], root, {"seeds": [7]}, inputs, "ptrpg", groups))
            output = root / "seed7/ptrpg"
            summary = json.loads((output / "summary.json").read_text())
            first, second, third = summary["runs"]
            self.assertLess(max(first["start"], second["start"]), min(first["end"], second["end"]))
            self.assertNotEqual(first["cpu_ids"], second["cpu_ids"])
            predecessor = next(r for r in (first, second) if r["cpu_ids"] == third["cpu_ids"])
            self.assertLessEqual(predecessor["end"], third["start"])
            for (domain, instance), result in zip(inputs, summary["runs"]):
                self.assertEqual(result["cpu_ids"], summary["cpu_ids_by_problem"][f"{domain}/{instance}"])
                self.assertTrue((output / domain / f"{instance}.log").is_file())


if __name__ == "__main__":
    unittest.main()
