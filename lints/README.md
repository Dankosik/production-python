# Mechanical Python floor and mutation exercise

Use [ruff.toml](ruff.toml), a strict static type checker (`ty`, `basedpyright`, `pyrefly`, or `mypy --strict`), and `pytest --strict-markers --strict-config -W error::RuntimeWarning -W error::ResourceWarning` directly. [The rejected fixture](testdata/rejected.py) deliberately triggers mutable defaults (`B006`, `RUF012`), dangling `create_task` (`RUF006`), blocking async `open`/`time.sleep` (`ASYNC230`, `PTH123`, `ASYNC251`), naive `datetime.now()` (`DTZ005`), positional bool trap (`FBT001`), blind `except Exception` (`BLE001`), production `assert` (`S101`), shell injection (`S602`), and banned `pickle` (`TID251`, `S301`). [The verifier](../scripts/check-lints.py) checks formatting and matches every JSON diagnostic to its exact rule and line, rejecting unexpected findings.

## See an equality mutation survive

In a disposable shell from the distribution root, run [mutmut 3+](https://mutmut.readthedocs.io/) against [examples/quota](../examples/quota/src/quota/limit.py) first *without* [test_equal.py](../examples/quota/tests/test_equal.py), then *with* it:

```sh
set -eu
src="$PWD/examples/quota"
tmp=$(mktemp -d)
cp -R "$src"/* "$tmp/"
rm "$tmp/tests/test_equal.py"
(cd "$tmp" && uv run --python 3.12 --with pytest --with mutmut --with-editable . mutmut run "quota.limit.x_admit*")
cp "$src/tests/test_equal.py" "$tmp/tests/"
(cd "$tmp" && rm -rf mutants && uv run --python 3.12 --with pytest --with mutmut --with-editable . mutmut run "quota.limit.x_admit*")
```

[test_quota.py](../examples/quota/tests/test_quota.py) alone checks values strictly inside (`7.99`) and outside (`8.01`), allowing the `amount <= limit.cap` → `amount < limit.cap` mutant to **survive**. Adding [test_equal.py](../examples/quota/tests/test_equal.py) (`amount == limit.cap`) **kills** that boundary mutant.

## When no automated operator matches

In a disposable copy of [examples/records](../examples/records/src/records/batch.py), replace `return RecordBatch(items=tuple(accepted))` with returning a caller's raw list (or add a pre-pass `sum(1 for _ in records)` before the loop). Re-run `pytest`: [test_records.py](../examples/records/tests/test_records.py) still passes because it passes a fresh list and never mutates it afterwards, while [test_repro.py](../examples/records/tests/test_repro.py) immediately turns red.

For real changes follow [mutation evidence and triage](../skills/python-testing/references/mutation.md#diff-mutations).
