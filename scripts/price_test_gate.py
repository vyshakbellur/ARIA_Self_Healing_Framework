"""Strict outcome gate for the authored catalog invariant, not generic Go scoring."""
import json

PACKAGE = "github.com/opentelemetry/opentelemetry-demo/src/product-catalog"
NAMES = ("zero", "control", "below_boundary", "boundary", "target")


def outcomes(text):
    found = {}
    for line in text.splitlines():
        if not line.startswith("{"):
            continue  # go download progress, not test evidence
        row = json.loads(line)
        if row.get("Action") == "build-fail":
            raise ValueError("build failure is not invariant failure")
        if row.get("Action") not in ("pass", "fail"):
            continue
        if row.get("Package") != PACKAGE:
            if row["Action"] == "fail":
                raise ValueError("unrelated package failed")
            continue
        key = row.get("Test", "package")
        if key in found:
            raise ValueError("duplicate test outcome")
        found[key] = row["Action"]
    return found


def verify(root):
    for phase in ("baseline", "mutant", "recovery"):
        expected = {"TestPriceMappingContract/" + name:
            "fail" if phase == "mutant" and name in ("boundary", "target") else "pass" for name in NAMES}
        expected.update({"TestPriceMappingContract": "fail" if phase == "mutant" else "pass",
                         "package": "fail" if phase == "mutant" else "pass"})
        if outcomes((root / f"{phase}.jsonl").read_text()) != expected:
            raise ValueError(f"unexpected {phase} outcomes")
    if (root / "mutant.exit").read_text().strip() != "1":
        raise ValueError("unexpected mutant exit")
    return {"unit_mechanism_gate": "passed", "vet_gate": "unresolved", "live_gate": "not_run"}
