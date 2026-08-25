# quilt-foundation

The 5-opcode VM that hosts the Quilt ecosystem. The foundation
layer that emerged from 10 rounds of multi-model research.

## What's here

- `director.py` — The multi-round, multi-model orchestrator
- `rounds/round_01.md` through `round_10.md` — 10 rounds of research
- `code/quilt_vm.py` — The 5-opcode Quilt VM (200 lines, 9 tests)
- `docs/` — The growing documentation

## The 5 opcodes

1. `BIND(name, value)` — make a thing
2. `LINK(a, b, type)` — connect things
3. `EFFECT(target, fn, inv)` — reversible transformation
4. `VIEW(target, viewer, projection?)` — project for viewer
5. `TICK(dt)` — advance time, process pending I/O

## The 8 polyformalisms

The VM hosts:
- Quilt cells
- Cordis plugins
- Spreadsheets (VisiCalc-style)
- MUDs
- TTRPGs (with perception checks)
- The bay dance (20 boats with periodic perception)
- The cowboy's morning report
- The bus (subscribers fired on TICK)

## Run

```bash
python3 code/quilt_vm.py
```

## Research rounds

Each round had 2 cast members (Hermes 405B + Qwen 72B) and ran
the question + the prior round's doc. See `rounds/` for the
10-round output.

## The deepest level

A runtime is a function from context to value with an inverse,
advanced by a clock that processes async I/O while projecting
a sync view.

## Version

0.1.0 — first public release.
