"""Read-only installed-HyperCat discovery; refuses to guess internal APIs.

Run from a clone with `pip install -e .` or PYTHONPATH=src.
"""
import importlib
import importlib.util
import json


def probe():
    if importlib.util.find_spec('hypercat') is None:
        return {'installed':False,'next':'Install existing HyperCat; no code changed'}
    root = importlib.import_module('hypercat')
    symbols = ('Category','Object','Morphism','Functor','NaturalTransformation',
               'TwoCategory','SimplicialSet')
    return {'installed':True,'public_symbols':{s:hasattr(root,s) for s in symbols},
            'path':getattr(root,'__file__',None)}

if __name__ == '__main__':
    print(json.dumps(probe(),indent=2))
