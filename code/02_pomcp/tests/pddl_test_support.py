"""Local PDDL readers for checking benchmark fixtures; no external code import."""
from pathlib import Path
import re


def parse(path):
    stack, roots = [], []
    text = re.sub(r';[^\n]*', '', Path(path).read_text()).lower()
    for token in re.findall(r'\(|\)|[^\s()]+', text):
        if token == '(':
            node = []
            (stack[-1] if stack else roots).append(node)
            stack.append(node)
        elif token == ')':
            stack.pop()
        else:
            stack[-1].append(token)
    assert not stack and len(roots) == 1
    return roots[0]


def section(tree, key):
    return next(node for node in tree if isinstance(node, list) and node[0] == key)
