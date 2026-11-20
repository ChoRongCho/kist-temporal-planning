"""Explicit nominal-outcome projection for legacy deterministic regression tests."""
import copy
from pathlib import Path
import tempfile
import yaml
from pomcp_cpp.temporal_input import compile_yaml


def nominal_domain(domain):
    result = copy.deepcopy(domain)
    for action in result['actions'].values():
        action.setdefault('transition', {'timing': 'at_end', 'outcomes': [
            {'name': 'completed', 'probability': 1, 'effects': []}]})
        for index, outcome in enumerate(action.get('transition', {}).get('outcomes', [])):
            outcome['probability'] = int(index == 0)
    return result


def compile_nominal(domain_path, problem_path):
    with tempfile.TemporaryDirectory() as directory:
        domain = Path(directory) / 'nominal-domain.yaml'
        domain.write_text(yaml.safe_dump(nominal_domain(yaml.safe_load(Path(domain_path).read_text())), sort_keys=False))
        return compile_yaml(domain, problem_path)
