
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Callable, Dict, Any, Iterable, Tuple
import math
import hashlib
import json

@dataclass(frozen=True)
class ArchSpec:
    name: str
    meta: Dict[str, Any] = field(default_factory=dict)

@dataclass
class ModelHandle:
    arch: ArchSpec
    weights: Dict[str, float]

@dataclass
class MetaOp:
    name: str
    apply_fn: Callable[[ModelHandle], ModelHandle]
    def apply(self, m: ModelHandle) -> ModelHandle: return self.apply_fn(m)

@dataclass
class MetaTransformer:
    name: str
    op: MetaOp
    def __rshift__(self, other: "MetaTransformer") -> "MetaTransformer":
        def composed(m: ModelHandle) -> ModelHandle:
            return other.op.apply(self.op.apply(m))
        return MetaTransformer(name=f"{self.name}∘{other.name}", op=MetaOp(f"{self.name}∘{other.name}", composed))

@dataclass(frozen=True)
class EmpiricalCertificate:
    """Evidence for a finite sample only; no universal/naturality assertion."""
    passed: bool
    worst: float
    epsilon: float
    sample_size: int
    sample_digest: str
    metric_name: str


@dataclass
class EmpiricalCommutationCheck:
    """Finite-sample ε-commutation test, *not* a categorical natural transformation."""
    lhs: MetaTransformer
    rhs: MetaTransformer
    eps: float
    metric: Callable[[ModelHandle, ModelHandle], float]

    def certify_report(self, models: Iterable[ModelHandle]) -> EmpiricalCertificate:
        if not math.isfinite(self.eps) or self.eps < 0:
            raise ValueError("ε must be finite and nonnegative")
        batch = list(models)
        if not batch:
            raise ValueError("An empty suite cannot certify any bound")
        digest_payload = [(m.arch.name, sorted(m.weights.items())) for m in batch]
        digest = hashlib.sha256(json.dumps(digest_payload, separators=(',', ':')).encode()).hexdigest()
        worst = 0.0
        for m in batch:
            a = self.lhs.op.apply(m)
            b = self.rhs.op.apply(m)
            d = self.metric(a, b)
            if not math.isfinite(d) or d < 0:
                raise ValueError("Metric must yield finite nonnegative numbers")
            worst = max(worst, d)
        return EmpiricalCertificate(worst <= self.eps, worst, self.eps,
                                    len(batch), digest,
                                    getattr(self.metric, '__name__', 'callable'))

    def certify(self, models: Iterable[ModelHandle]) -> Tuple[bool, float]:
        """Backward-compatible pair; prefer certify_report for metadata."""
        report = self.certify_report(models)
        return report.passed, report.worst


class NaturalTransformation(EmpiricalCommutationCheck):
    """Deprecated compatibility name: an *empirical* checker, not a naturality proof.

    For a genuine natural transformation the domain/codomain functors,
    components, and naturality squares must all be supplied and proved.
    """

def lora_attach(scale: float = 0.1) -> MetaTransformer:
    def _apply(m: ModelHandle) -> ModelHandle:
        new = {k: v + scale for k,v in m.weights.items()}
        return ModelHandle(m.arch, new)
    return MetaTransformer("LoRA_attach", MetaOp("LoRA_attach", _apply))

def quantize(step: float = 0.5) -> MetaTransformer:
    def _apply(m: ModelHandle) -> ModelHandle:
        new = {k: round(v/step)*step for k,v in m.weights.items()}
        return ModelHandle(m.arch, new)
    return MetaTransformer("Quantize", MetaOp("Quantize", _apply))

def prune(threshold: float = 0.05) -> MetaTransformer:
    def _apply(m: ModelHandle) -> ModelHandle:
        new = {k: (0.0 if abs(v) < threshold else v) for k,v in m.weights.items()}
        return ModelHandle(m.arch, new)
    return MetaTransformer("Prune", MetaOp("Prune", _apply))
