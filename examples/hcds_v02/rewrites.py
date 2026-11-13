"""Proof-relevant string rewriting; do not equate paths with same endpoints."""
from dataclasses import dataclass
from typing import Tuple

@dataclass(frozen=True)
class Rule:
    name: str
    lhs: str
    rhs: str

@dataclass(frozen=True)
class Step:
    source: str
    target: str
    rule: str
    position: int

@dataclass(frozen=True)
class Trace:
    steps: Tuple[Step, ...]

    def __post_init__(self):
        if not self.steps:
            raise ValueError("trace must have at least one step")
        for left,right in zip(self.steps, self.steps[1:]):
            if left.target != right.source:
                raise ValueError("broken proof trace")

    @property
    def source(self):
        return self.steps[0].source

    @property
    def target(self):
        return self.steps[-1].target

@dataclass(frozen=True)
class DeclaredThreeCell:
    name: str
    left: Trace
    right: Trace

    def __post_init__(self):
        if (self.left.source, self.left.target) != (self.right.source, self.right.target):
            raise ValueError("3-cell boundaries must be parallel")
        if self.left == self.right:
            raise ValueError("this example expects distinct proof histories")
        # Important: naming this cell is a PRESENTATION choice, not a theorem
        # forced merely by equality of the boundaries.


def successors(word: str, rules: Tuple[Rule, ...]) -> Tuple[Step,...]:
    steps = []
    for rule in rules:
        if not rule.lhs:
            raise ValueError('empty lhs would admit nonterminating insertions')
        for index in range(len(word) - len(rule.lhs) + 1):
            if word[index:index+len(rule.lhs)] == rule.lhs:
                target = word[:index] + rule.rhs + word[index+len(rule.lhs):]
                steps.append(Step(word, target, rule.name, index))
    return tuple(steps)


def normal_traces(word: str, rules: Tuple[Rule, ...], max_steps=12):
    """Returns all bounded derivations ending in normal forms; no termination claim."""
    if max_steps <= 0:
        raise ValueError('positive bound required')
    def walk(current, prefix, budget):
        options = successors(current, rules)
        if not options:
            return [Trace(prefix)] if prefix else []
        if budget == 0:
            return []
        out = []
        for step in options:
            out.extend(walk(step.target, prefix + (step,), budget - 1))
        return out
    return walk(word, (), max_steps)


def demo():
    rho=(Rule('rho','aa','a'),)
    paths = normal_traces('aaa', rho)
    gamma = DeclaredThreeCell('critical_peak_of_idempotence',paths[0],paths[1])
    bad = (Rule('sigma','ab','a'), Rule('tau','ba','b'))
    bad_normals = {p.target for p in normal_traces('aba',bad)}
    return {'number_of_histories':len(paths),
            '3_cell':gamma.name,
            'nonconfluent_normal_forms':sorted(bad_normals)}

if __name__ == '__main__':
    print(demo())
