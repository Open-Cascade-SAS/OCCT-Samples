# DatumGuard

[DatumGuard](https://github.com/tjwnsdhfz/datumguard#readme) checks generated
CAD files against design requirements. For supported solid parts, its
[Python worker](https://github.com/tjwnsdhfz/datumguard/blob/main/src/datumguard/cad_worker.py)
uses CadQuery to export a STEP file. A separate process reimports the
serialized model and measures its geometry. Both processes use the same
OCCT kernel.

The [mounting plate example](https://github.com/tjwnsdhfz/datumguard/blob/main/examples/step_check.py)
moves one hole from X = −45 mm to X = −43 mm while keeping the original
requirements. Both solids have the same volume and a 120 × 80 × 8 mm bounding
box. The first passes all 15 checks. The second fails the hole position
check, so DatumGuard withholds the STEP file and ZIP bundle.

To reproduce the comparison, clone the [repository](https://github.com/tjwnsdhfz/datumguard)
and run the command below from its root with [uv](https://docs.astral.sh/uv/).
The [examples guide](https://github.com/tjwnsdhfz/datumguard/blob/main/examples/README.md)
describes the local fixtures and expected results.

```sh
uv run --python 3.12 --frozen --no-dev python examples/step_check.py
```
