"""Compares a --hash-out file with the TriCNES one: hashcmp.py OURS TRIC. Leaves out hw (never comparable between the two).
trace is a running hash: one differing moment marks every later line, so only its first frame says anything."""
import sys
A, B = ([l.split() for l in open(f)] for f in sys.argv[1:3])
cpu = [i for i, (a, b) in enumerate(zip(A, B)) if a[3:-1] != b[3:-1]]
mem = [i for i, (a, b) in enumerate(zip(A, B)) if a[2] != b[2]]
tr = next((i for i, (a, b) in enumerate(zip(A, B)) if a[1] != b[1]), None)
print('  TriCNES, %d frames: PC/registers/cycles differ in %d; memory+picture differ in %d %s; trace first differs at %s'
      % (len(A), len(cpu), len(mem), mem[:20], tr))
sys.exit(bool(cpu) or len(A) != len(B))
