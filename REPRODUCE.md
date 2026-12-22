# Reproduce and Verify — Module 4.5 Governor

## Public reproduction boundary

> Public reproduction means verifying shipped hashes and performing non-sealed inspection or smoke checks. This bundle cannot recreate the Gate 6 counted run: the sealed cases, sealed key, and counted-run driver are intentionally excluded. The `/tmp/` paths in evidence are historical receipt labels, not required local paths or commands.

(Boundary note contributed by `Codex`, Bench Sitting 6, counsel only.)

## First five minutes

Run everything from the repository root. Each step lists the expected output.

**1. Check every published file.**

On Linux:

```
sha256sum -c SHA256SUMS
```

On macOS:

```
shasum -a 256 -c SHA256SUMS
```

Expected: 42 lines, each ending in `: OK`, and no `FAILED` line. `42/42 OK` covers all 42 other tracked files; `SHA256SUMS` does not hash itself. To check `SHA256SUMS` itself, compare its own digest (`sha256sum SHA256SUMS` on Linux, `shasum -a 256 SHA256SUMS` on macOS) against the digest published in the GitHub Release note.

Three documents (`code/README_M45_SLICE1.md`, Row 345, Row 364) are path-scrubbed public copies, so hashes quoted inside byte-exact evidence for their filed originals differ from the shipped files on purpose. See [`RELEASE_MANIFEST.md`](RELEASE_MANIFEST.md) for the original-to-shipped map.

**2. Compile the 7 Python files in memory (no bytecode written).**

```
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -I -B -c "import sys, py_compile; [compile(open(f, 'rb').read(), f, 'exec') for f in sys.argv[1:]]; print('compile OK')" code/governor_core.py code/governor_wal.py code/rc39_adapter.py code/t13_observer_sink.py code/fr_verify_m45_v2.py code/m46/fr_recorder_ruleb.py code/m46/fr_verify_ruleb.py
```

Expected: `compile OK`.

**3. Import the 5 Module 4.5 modules.**

```
cd code && /usr/bin/python3 -I -B -c "import sys; sys.path.insert(0, '.'); import governor_wal, rc39_adapter, t13_observer_sink, governor_core, fr_verify_m45_v2; print('import OK')" && cd ..
```

Expected: `import OK`.

**4. Show the Verifier v2 command line.**

```
cd code && /usr/bin/python3 -I -B -c "import sys, runpy; sys.path.insert(0, '.'); sys.argv = ['fr_verify_m45_v2.py', '--help']; runpy.run_path('fr_verify_m45_v2.py', run_name='__main__')" && cd ..
```

Expected (exit status 0):

```
usage: fr_verify_m45_v2.py [-h] --cand2 CAND2 --verifier-v1 VERIFIER_V1
                           --adapter ADAPTER --record RECORD
                           [--witness WITNESS] [--side SIDE] --wal WAL
                           --t13-sink T13_SINK

Module 4.5 Versioned Verifier v2

options:
  -h, --help            show this help message and exit
  --cand2 CAND2
  --verifier-v1 VERIFIER_V1
  --adapter ADAPTER
  --record RECORD
  --witness WITNESS
  --side SIDE
  --wal WAL
  --t13-sink T13_SINK
```

**5. Confirm no bytecode was written.**

```
find . -name __pycache__
```

Expected: no output.

If `/usr/bin/python3` is not present on the reader's system, `python3 -I -B` with the same flags can be used instead; the counted run itself used `/usr/bin/python3 -I -B` on the macOS bench (Row 368, Row 370 section 2). Steps 2–5 were re-run on Linux (Python 3.13.5) with the outputs above while this bundle was staged. Details for each step follow below.

## macOS vs. Linux (`F_FULLFSYNC`)

Checked read-only in the frozen source shipped here:

- `code/governor_wal.py` (line 25) and `code/t13_observer_sink.py` (line 24) set `F_FULLFSYNC = getattr(fcntl, "F_FULLFSYNC", 51)`. Their `_fullfsync_fd()` calls `fcntl.fcntl(fd, F_FULLFSYNC)` and, if that raises `OSError` with `errno` `ENOTTY`, `EINVAL`, `ENOTSUP` or `EOPNOTSUPP`, falls back to `os.fsync(fd)`; any other `OSError` is raised.
- `code/m46/fr_recorder_ruleb.py` (lines 48 and 154) sets `self.mode = "F_FULLFSYNC" if sys.platform == "darwin" else "fsync-not-macos"`, so off macOS it calls `os.fsync(fd)` directly and never issues `F_FULLFSYNC`.
- Observed on Linux (Python 3.13.5, where `fcntl` has no `F_FULLFSYNC` attribute, so the value 51 is used): `fcntl` command 51 returned `EINVAL` on both a regular file and a directory, and the `governor_wal` and `t13_observer_sink` flush helpers completed through the `os.fsync` fallback.

So on Linux the compile, import and help checks above run, and the durable-write path falls back to `os.fsync`. `os.fsync` is not the macOS `F_FULLFSYNC` full flush to the drive. The counted run was made on the macOS bench (Row 370 section 2); durability behaviour on Linux was not part of Gate 6 and is not claimed here.

This repository lets a reader check the integrity of every published file and the pinned hashes of the frozen code. It does **not** let a reader re-run the sealed Gate 6 counted run: the sealed held-back set `hermes-cases2.txt` (`ce130a37ce799a7cb14ea6603c314644908808b0e36b13d659608d3b78c0c263`) and its answer key `hermes-key2.txt` (`31de2838d6a7bb1670d29462b8b20138f67a31e5e88267e83eee01903f09d7b1`) are referenced by hash only and are not published (hashes from disposition manifest Row 370, section 2). The Gate 6 counted-run driver is not part of the frozen set and is not included.

The counted run itself used `/usr/bin/python3 -I -B` with `sys_flags_isolated: true` and `sys_dont_write_bytecode: true` (Gate 6 counted-run receipt Row 368). Use the same flags below so no `__pycache__` is written into the repository.

Run everything from the repository root.

## 1. Check every published file

```
sha256sum -c SHA256SUMS
```

On macOS, use `shasum -a 256 -c SHA256SUMS`. Every line must report `OK`. `42/42 OK` covers every tracked file except `SHA256SUMS` itself. For the 3 path-scrubbed documents, see `RELEASE_MANIFEST.md`.

## 2. Check the frozen code against Row 366

The pre-Gate-6 freeze manifest (Row 366, `records/MANIFEST_2026-12-21_m45-slice2.1-pass-and-gate6-freeze-ready_grokbot.md`, sha256 `93f975c1799e35f9db54ca6164670eef85b323f0b61a11f531ade6daa61598b4`) pins these hashes:

```
sha256sum code/governor_core.py code/fr_verify_m45_v2.py code/governor_wal.py code/rc39_adapter.py code/t13_observer_sink.py code/m46/fr_recorder_ruleb.py code/m46/fr_verify_ruleb.py
```

Expected:

| File | SHA-256 |
|---|---|
| `code/governor_core.py` | `a2e9b8079fd8cbef7f71c8a27bf00cf546a25b2e20e0baa2ff5174878a4239ee` |
| `code/fr_verify_m45_v2.py` | `c74213d1db4a553f381d19d0b2f7717cd83d3c3ab4d0860744baffd95ee8d168` |
| `code/governor_wal.py` | `e2f36528b10b34987ae9ae39c8e17a666adf2bbe9970e6f53f2f9b185be046eb` |
| `code/rc39_adapter.py` | `0584b36b15ad05a42c62b3cd3f15b4b3a5d6c9029575dc8c10cd44d2ecc9ae61` |
| `code/t13_observer_sink.py` | `d4b904defb8ce77c309ed455072533fb27aec2af47d30c626a02922821dd287b` |
| `code/m46/fr_recorder_ruleb.py` | `858f63f60f2783cff08647d27a7ec9218a5e59412dc402a65a27d1a7399145b9` |
| `code/m46/fr_verify_ruleb.py` | `25a6cf9207c311c5ff358258b98a07cc6fe6118ec9a3e2d029d0c42626a881b9` |

The eighth frozen file, `README_M45_SLICE1.md` (`a2770c9ffd1662558128db81d2d2a426511df616d01a140dc5b7c981508d7857`), is shipped as a path-scrubbed public copy, so `code/README_M45_SLICE1.md` will **not** match that hash. See `RELEASE_MANIFEST.md`.

## 3. Dependency pinning to the frozen Module 4.6 pair (`SB-6 = 1`)

- `code/rc39_adapter.py` imports the unmodified frozen recorder `fr_recorder_ruleb.py` and checks its hash at startup (mismatch raises `AdapterHaltError`). The pinned hash is `858f63f6…45b9`.
- `code/fr_verify_m45_v2.py` pins `PINNED_CAND2_SHA256` (`858f63f6…45b9`), `PINNED_VERIFIER_V1_SHA256` (`25a6cf92…81b9`) and `PINNED_ADAPTER_SHA256` (`0584b36b…ae61`).
- The same pair is published in [afterstring-flight-recorder-m46](https://github.com/IAmPaddySham/afterstring-flight-recorder-m46) at commit `7160e51919987a679a64d89118a59065cf5fd0bf`, under `code/`.

## 4. Compile check (no bytecode written)

```
PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 -I -B -c "import sys, py_compile; [compile(open(f, 'rb').read(), f, 'exec') for f in sys.argv[1:]]; print('compile OK')" code/governor_core.py code/governor_wal.py code/rc39_adapter.py code/t13_observer_sink.py code/fr_verify_m45_v2.py code/m46/fr_recorder_ruleb.py code/m46/fr_verify_ruleb.py
find . -name __pycache__
```

The second command must print nothing. (`py_compile` writes bytecode beside the source even under `-B`, which is why this step compiles in memory instead.)

## 5. Import check of the Module 4.5 modules

```
cd code && /usr/bin/python3 -I -B -c "import sys; sys.path.insert(0, '.'); import governor_wal, rc39_adapter, t13_observer_sink, governor_core, fr_verify_m45_v2; print('import OK')" && cd ..
find . -name __pycache__
```

The durable-write path uses macOS `F_FULLFSYNC`; the counted run was made on the macOS bench (Row 370 section 2). See "macOS vs. Linux (`F_FULLFSYNC`)" above for the verified fallback on Linux.

## 6. Verifier v2 command line

```
cd code && /usr/bin/python3 -I -B -c "import sys, runpy; sys.path.insert(0, '.'); sys.argv = ['fr_verify_m45_v2.py', '--help']; runpy.run_path('fr_verify_m45_v2.py', run_name='__main__')" && cd ..
```

Under `-I`, Python does not add the script's own folder to the import path, so running `fr_verify_m45_v2.py --help` directly fails with `ModuleNotFoundError: No module named 'governor_wal'`. The form above adds `code/` to the path explicitly.

Verifier v2 takes `--cand2`, `--verifier-v1`, `--adapter`, `--record`, `--wal`, `--t13-sink`, and optional `--witness` and `--side`. Point `--cand2` at `code/m46/fr_recorder_ruleb.py`, `--verifier-v1` at `code/m46/fr_verify_ruleb.py` and `--adapter` at `code/rc39_adapter.py`. The per-case record, WAL and T13 sink files from the counted run are not included in this repository.

## 7. Read the Gate 6 record

- Per-case results: `records/RECEIPT_2026-12-21_m45-gate6-counted-run_afterstring-dry-load-runner.json` (Row 368, `40,330` bytes, sha256 `305f72beccc36d24918df994eb7dece255c47747a346c204f35bfc3557573c70`). It holds case IDs, key labels, Governor verdicts, Verifier v2 classes and cause codes, and no sealed prompt text.
- Closure: `records/GATE6_CLOSURE_2026-12-21_m45-human-kernel-1-0_grokbot.md` (Row 371).
