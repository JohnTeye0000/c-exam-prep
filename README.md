# COE 251 C-programming mid-sem exam simulator

Personal practice tool (not an official university system).

## Run

```
pip install ziglang        # one-time: gives a real C compiler (clang) -> `python -m ziglang cc`
node server.js             # then open http://localhost:3000   (PORT=3100 node server.js for another port)
```

The first compile takes ~30 s (compiler cache warm-up); after that ~3 s. No npm dependencies.

## What is in it
- **Objective** (1224 questions): full exam, practice, weakness, topic and previous-question modes.
  Sources are labelled: 1121 from your PDF bank, 24 from your VClass quizzes 6 and 7, 79 generated
  (answers computed by compiling and running the code).
- **Live coding** (29 questions, 3 levels): CodeMirror editor, real compile and run, stdin, public + hidden tests,
  solution review after marking, timed exam mode.
- **Full midsem simulation**: Part A + Part B with timers and a combined report.
- **My progress**: stored in this browser (localStorage), weaknesses and recommended practice.
- **Assessment report**: what was observed vs inferred vs speculative about the real assessments.

## Rebuild data
`python tools/build_data.py` (re-verifies every coding reference solution against its oracle).
Bank answer keys that depend on a 32-bit/legacy compiler are flagged inside the questions.

## Static hosting (GitHub Pages)
Run `python tools/build_pages.py` to build `docs/`: the site plus a WebAssembly build of clang/lld (vendor-wasm/, from the Apache-2.0 wasm-clang project), so C compiles in the browser with no server. `node tools/static.js docs 3200` previews it. Note: with no server, test cases and solutions ship to the browser. In-browser programs are 32-bit wasm and bad pointer accesses are not trapped like on a PC.

vendor-wasm/ is not committed (docs/wasm already holds the binaries). To rebuild, download clang, lld, memfs and sysroot.tar from https://binji.github.io/wasm-clang/ into vendor-wasm/.
