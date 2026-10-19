from datetime import datetime, timezone
from hashlib import sha256
import json
import pytest
from aria.investigation.replay_context import assemble

NOW = datetime(2026, 9, 27, tzinfo=timezone.utc)
OBS = json.dumps({"cutoff": NOW.isoformat()}).encode()

def resource():
    return dict(id="s1", kind="source", service="catalog", path="main.go", revision="image",
                assurance="local build", acquired_at=NOW.isoformat(), sha256=sha256(b"code").hexdigest(), content="code")

def test_exact_content_and_no_mutation():
    r = resource()
    packet = assemble(OBS, [r], cutoff=NOW)
    assert json.loads(packet)["resources"][0] == r
    r["content"] = "changed"
    assert json.loads(packet)["resources"][0]["content"] == "code"

@pytest.mark.parametrize("field,value", [("content", "wrong"), ("acquired_at", "2027-01-01T00:00:00+00:00"), ("kind", "oracle"), ("acquired_at", "2026-09-27")])
def test_invalid_resources(field, value):
    r = resource()
    r[field] = value
    with pytest.raises(ValueError):
        assemble(OBS, [r], cutoff=NOW)

def test_duplicate_budget_and_unapproved_fields():
    r = resource()
    with pytest.raises(ValueError):
        assemble(OBS, [r, r], cutoff=NOW)
    with pytest.raises(ValueError):
        assemble(OBS, [r], cutoff=NOW, max_bytes=1)
    r["oracle"] = "answer"
    with pytest.raises(ValueError):
        assemble(OBS, [r], cutoff=NOW)
