# Did the intended pytest case finish?

Run `pytest` with strict warnings, markers, config, and machine-readable JUnit XML stored outside the tree:

```sh
pytest --strict-markers --strict-config -W error::RuntimeWarning -W error::ResourceWarning \
  --junitxml="${report:?set a report path outside the tree}" tests/
```

`-W error::RuntimeWarning` turns unawaited coroutines (`coroutine '...' was never awaited`) into hard failures, and `-W error::ResourceWarning` (paired with `python -X dev` to emit them) fails on unclosed files and sockets instead of passing silently.

Inspect the XML report even on passing runs:
- **Zero-test trap:** `pytest -k <expr>` exits `5` when zero tests match, yet CI scripts or wrappers can mask exit `5`, or a broad filter can run unrelated tests while skipping the target. Confirm the exact expected node IDs (`classname` + `name`, including parametrized suffixes) appear in `testcase` elements.
- **Hidden skips & `xfail` masks:** a file or fixture calling `pytest.skip(...)` or an unstrict `@pytest.mark.xfail` still exits `0`. Count `skipped`, `failures`, and `errors` explicitly; a skipped case never proves a passing contract.

Check one required test case in a single JUnit XML report with stdlib Python:

```sh
python3 - "${report:?}" "${test_name:?}" <<'EOF'
import sys, xml.etree.ElementTree as ET

report, expected = sys.argv[1], sys.argv[2]
root = ET.parse(report).getroot()
matches = [tc for tc in root.iter("testcase") if tc.attrib.get("name") == expected]
if len(matches) != 1:
    sys.exit(f"expected 1 match for {expected!r}, found {len(matches)}")
tc = matches[0]
bad = [c.tag for c in tc if c.tag in ("failure", "error", "skipped")]
if bad:
    sys.exit(f"{expected!r} did not pass: {bad}")
print(f"OK: {expected} ran and passed")
EOF
```

For a test freeze, capture the sorted inventory from `pytest --collect-only -q` alongside exact executed `testcase` names and outcomes from identical runs (`sys.executable`, markers, plugins, `PYTHONHASHSEED`, and Hypothesis/random seeds). Investigate any difference before accepting evidence.
