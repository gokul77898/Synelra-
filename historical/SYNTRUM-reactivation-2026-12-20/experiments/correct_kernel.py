"""Read-only batched replay of the original two-bank autonomous controller."""
import ctypes as ct
from functools import lru_cache
from pathlib import Path
import subprocess
import sys
import numpy as np

SOURCE = Path(__file__).with_suffix('.c')
LIB = SOURCE.with_suffix('.dylib' if sys.platform == 'darwin' else '.so')


def build():
    """Compile once before worker creation. Subsequent worker loads are read only."""
    flags = ['-dynamiclib'] if sys.platform == 'darwin' else ['-shared', '-fPIC']
    subprocess.run(['clang', '-std=c11', '-O3', '-ffp-contract=off', *flags,
                    str(SOURCE), '-o', str(LIB), '-lm'], check=True)
    return LIB


@lru_cache(maxsize=1)
def _kernel():
    if not LIB.is_file():
        raise RuntimeError('First call experiments.correct_kernel.build() in the parent')
    f = ct.CDLL(str(LIB)).rollout
    u = np.ctypeslib.ndpointer(dtype=np.uint8, flags=('C_CONTIGUOUS', 'ALIGNED'))
    d = np.ctypeslib.ndpointer(dtype=np.float64, flags=('C_CONTIGUOUS', 'ALIGNED'))
    f.argtypes = [ct.c_size_t, d,d,d,d,d,d,ct.c_double,u,u,u,d,u,u,ct.c_void_p]
    f.restype = ct.c_int
    return f


def _state(b):
    if (not b.options.paths or not b.options.relative or b.options.fixed_gate or
            b.config.sensory != 'adaptive' or b.config.adaptation):
        raise ValueError('Only the existing two-pathway adaptive sensory circuit is supported')
    shapes = [(2,12,4), (4,), (2,4,12,13), (2,4,13), (2,), (2,)]
    state = [b.bank, b.bias, b.models, b.model_offset, b.model_loss, b.routing]
    arrays = [np.ascontiguousarray(x,dtype=np.float64) for x in state]
    if any(x.shape != shape or not np.isfinite(x).all() for x,shape in zip(arrays,shapes)):
        raise ValueError('Invalid controller arrays')
    if (not 0. <= b.drive <= 1. or (b.routing < 0).any() or
            abs(b.routing.sum()-1.) > 1.e-12 or (b.bank[:,~b.contacts]!=0).any()):
        raise ValueError('Invalid drive, routing or support')
    return arrays


def evaluate(b, worlds, clocks, ranks, mapping, *, diagnostic=False):
    """Return uint8 [replicate, time, (receptor code, command + 4*wall + 8*paid)].

    Pass diagnostic=True to additionally return [replicate, time, 18] containing
    12 firing fractions, two routing shares, then four motor potentials.
    """
    arrays = _state(b)
    grids = np.stack([w.grid for w in worlds])
    if (grids.shape != (5,7,7) or not np.isin(grids,[0,1,2]).all()
            or not np.all(grids[:,[0,-1],:]==1) or not np.all(grids[:,:,[0,-1]]==1)
            or not np.all((grids==1).sum((1,2))==28)
            or not np.all((grids==2).sum((1,2))==4)
            or any(w.pending or w.grid[w.pos]!=0 or min(w.pos)<1 or max(w.pos)>5 for w in worlds)):
        raise ValueError('Expected five fresh held obstacle layouts')
    starts = np.asarray([w.pos[0]*7+w.pos[1] for w in worlds],dtype=np.uint8)
    if tuple(sorted(mapping)) != (0,1,2,3):
        raise ValueError('Expected a command permutation')
    commands = np.ascontiguousarray(mapping,dtype=np.uint8)
    clocks = np.ascontiguousarray(clocks,dtype=np.float64)
    n = len(clocks)
    if clocks.shape != (n,100,4) or n < 1 or not np.isfinite(clocks).all() or (clocks<0).any():
        raise ValueError('Invalid motor clock tape')
    ranks = np.ascontiguousarray(ranks)
    if ranks.shape != (n,100) or ranks.dtype != np.uint8 or ranks.max() > 16:
        raise ValueError('Invalid food rank tape')
    result = np.empty((n,100,2),dtype=np.uint8)
    detail = np.empty((n,100,18),dtype=np.float64) if diagnostic else None
    code = _kernel()(n,*arrays,b.drive,np.ascontiguousarray(grids,dtype=np.uint8),
                     starts,commands,clocks,ranks,result,detail.ctypes.data if diagnostic else None)
    if code:
        raise ValueError('No eligible cell for the food tape')
    return (result,detail) if diagnostic else result


if __name__ == '__main__':
    print(build())
