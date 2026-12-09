"""Directed histories and replayable typed rewrites; independent of domain semantics."""
from dataclasses import dataclass
from enum import Enum
from collections import deque
import hashlib
import json
from types import MappingProxyType


@dataclass(frozen=True)
class Arrow:
    id: str
    source: str
    target: str
    def __post_init__(self):
        if any(not isinstance(x,str) or not x for x in (self.id,self.source,self.target)):
            raise ValueError('Expected nonempty IDs')


@dataclass(frozen=True)
class History:
    start: str
    arrows: tuple = ()
    def __post_init__(self):
        if not isinstance(self.start,str) or not self.start: raise ValueError('Invalid start')
        object.__setattr__(self,'arrows',tuple(self.arrows))
        if any(not isinstance(x,str) or not x for x in self.arrows): raise ValueError('Invalid arrow ID')


@dataclass(frozen=True)
class Rule:
    id: str
    lhs: History
    rhs: History
    reversible: bool = False
    def __post_init__(self):
        if not isinstance(self.id,str) or not self.id or type(self.reversible) is not bool:
            raise ValueError('Invalid rule')


@dataclass(frozen=True)
class Step:
    rule: str
    offset: int
    reverse: bool = False
    def __post_init__(self):
        if type(self.offset) is not int or self.offset<0 or type(self.reverse) is not bool: raise ValueError('Invalid step')


class Status(Enum):
    VALID='valid'
    INVALID='invalid'
    UNKNOWN='unknown'
    STALE='stale'


class RewriteSystem:
    """Explicit finite graph and directed parallel-path rules (free path semantics)."""
    def __init__(self,arrows,rules=()):
        arrows,rules=tuple(arrows),tuple(rules)
        self._arrows=MappingProxyType({a.id:a for a in arrows})
        self._rules=MappingProxyType({r.id:r for r in rules})
        if len(self._arrows)!=len(arrows) or len(self._rules)!=len(rules): raise ValueError('Duplicate ID')
        for r in rules:
            if r.lhs.start!=r.rhs.start or self.end(r.lhs)!=self.end(r.rhs): raise ValueError('Rule must have parallel boundaries')
    @property
    def arrows(self): return self._arrows
    @property
    def rules(self): return self._rules
    def vertices(self,h):
        v=[h.start]
        for a in h.arrows:
            e=self.arrows[a]
            if e.source!=v[-1]: raise ValueError('History not composable')
            v.append(e.target)
        return tuple(v)
    def end(self,h): return self.vertices(h)[-1]
    def compose(self,h,k):
        if self.end(h)!=k.start: raise ValueError('History boundary mismatch')
        self.end(k)
        return History(h.start,h.arrows+k.arrows)
    def apply(self,h,step):
        v=self.vertices(h); r=self.rules[step.rule]
        if step.reverse and not r.reversible: raise ValueError('Rule is directed')
        a,b=(r.rhs,r.lhs) if step.reverse else (r.lhs,r.rhs)
        i=step.offset
        if i>=len(v) or v[i]!=a.start or h.arrows[i:i+len(a.arrows)]!=a.arrows: raise ValueError('No matching typed subpath')
        out=History(h.start,h.arrows[:i]+b.arrows+h.arrows[i+len(a.arrows):])
        if self.end(out)!=v[-1]: raise ValueError('Changed boundary')
        return out
    def digest(self):
        d={'arrows':[vars(self.arrows[k]) for k in sorted(self.arrows)],
           'rules':[{'id':r.id,'lhs':vars(r.lhs),'rhs':vars(r.rhs),'reversible':r.reversible} for r in sorted(self.rules.values(),key=lambda r:r.id)]}
        return hashlib.sha256(json.dumps(d,sort_keys=True,separators=(',',':')).encode()).hexdigest()
    def search(self,start,target,budget=1000,max_length=100):
        """Bounded BFS; failure to find a derivation is UNKNOWN, never a proof of inequality."""
        if type(budget) is not int or budget<0 or type(max_length) is not int or max_length<0: raise ValueError('Invalid search bounds')
        try:
            if start.start!=target.start or self.end(start)!=self.end(target): return Status.INVALID,None
        except (ValueError,KeyError): return Status.INVALID,None
        if start==target: return Status.VALID,RewriteCertificate(self.digest(),start,target,())
        q=deque([(start,())]); seen={start}
        for _ in range(budget):
            if not q: break
            h,trace=q.popleft()
            for r in sorted(self.rules.values(),key=lambda r:r.id):
                for rev in ((False,True) if r.reversible else (False,)):
                    for i in range(len(h.arrows)+1):
                        s=Step(r.id,i,rev)
                        try: out=self.apply(h,s)
                        except (KeyError,ValueError): continue
                        if len(out.arrows)>max_length: continue
                        if out==target: return Status.VALID,RewriteCertificate(self.digest(),start,target,trace+(s,))
                        if out not in seen: seen.add(out); q.append((out,trace+(s,)))
        return Status.UNKNOWN,None


@dataclass(frozen=True)
class RewriteCertificate:
    model_digest: str
    source: History
    target: History
    steps: tuple
    def __post_init__(self): object.__setattr__(self,'steps',tuple(self.steps))
    def verify(self,system):
        if system.digest()!=self.model_digest: return Status.STALE
        try:
            h=self.source; system.end(h)
            for s in self.steps: h=system.apply(h,s)
            return Status.VALID if h==self.target else Status.INVALID
        except (KeyError,ValueError,TypeError): return Status.INVALID
    def to_json(self):
        return json.dumps({'version':1,'model_digest':self.model_digest,'source':vars(self.source),'target':vars(self.target),'steps':[vars(s) for s in self.steps]},sort_keys=True)
    @classmethod
    def from_json(cls,raw):
        d=json.loads(raw)
        if d['version']!=1: raise ValueError('Unsupported certificate version')
        return cls(d['model_digest'],History(**d['source']),History(**d['target']),tuple(Step(**s) for s in d['steps']))
