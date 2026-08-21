# Real-World LUCAS Benchmark

Status: **not yet computed** because the licensed raw LUCAS 2015 TOPSOIL dataset is not present locally.

Expected local folder:

```text
/Users/westerops/Documents/TRAILS4SOIL/data/external/lucas2015
```

The raw dataset requires registration/licensing and must not be committed or redistributed. Place an authorised copy of the LUCAS 2015 TOPSOIL table under the expected folder, then run:

```bash
PYTHONPATH=. .venv/bin/python -m benchmark.real_lucas.run_benchmark
```

Official source: European Commission JRC / ESDAC LUCAS 2015 TOPSOIL, DOI `10.2905/JRC.FKE6470`.

Message from loader:

```text
No LUCAS raw tables found in /Users/westerops/Documents/TRAILS4SOIL/data/external/lucas2015. Place authorised LUCAS 2015 TOPSOIL files here; raw files are ignored by git.
```
