# Fastest Run-Length Encoder

[![make.fun](https://img.shields.io/badge/make.fun-bounty-blue)](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58)
[![Python 3.13](https://img.shields.io/badge/Python-3.13-yellow)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green)](LICENSE)

A byte-parallel (SWAR) run-length encoder for the make.fun bounty
[Fastest Run-Length Encoder](https://make.fun/bounty/u-hazel-marten-61-8892-fastest-run-length-encoder-8d64be58).

`main.py` reads the single input file in `/input` (or
`$MAKEFUN_INPUT_DIR`), encodes each maximal run of a lowercase letter as
the letter followed by its decimal length (`aaabbc` -> `a3b2c1`), and
writes the answer to the matching file in `/output` (or
`$MAKEFUN_OUTPUT_DIR`).

The inner work is done with whole-integer operations: run ends are found
with one XOR and a nonzero-byte test, digit bytes are bumped in parallel
for runs of each length up to 11, and a single translate-delete compacts
the interleaved letter/digit buffer into the final answer. Longer runs
are spliced in from their exact lengths afterwards.
