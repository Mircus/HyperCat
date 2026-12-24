"""Application-independent data geometries and manipulation primitives."""
from .shapes import ShapeArrow, ShapeCategory, Cell, Hyperdata, globe_shapes
from .operads import Operation, Tree, FreeOperad, FiniteOperad, OperadicTreeSet

__all__ = ['ShapeArrow','ShapeCategory','Cell','Hyperdata','globe_shapes',
           'Operation','Tree','FreeOperad','FiniteOperad','OperadicTreeSet']
from .histories import Arrow, History, Rule, Step, Status, RewriteSystem, RewriteCertificate
__all__ += ['Arrow','History','Rule','Step','Status','RewriteSystem','RewriteCertificate']
from .shapes import simplex_shapes
from .operads import TreeShape, decorations, insert_unit
__all__ += ['simplex_shapes','TreeShape','decorations','insert_unit']

from .matching import match
__all__.append("match")
from .extensions import extend
from .cubes import cube_shapes, representable

__all__ += ["extend", "cube_shapes", "representable"]
