import pytest
from scripts.audit_demo_provenance import audit

IMAGE = "registry/demo@sha256:" + "a" * 64


def test_matching_label_not_attestation():
    result = audit({"services": {"catalog": {"image": IMAGE}}},
        {"catalog": {"digest": IMAGE, "labels": {"org.opencontainers.image.revision": "revision"}}}, "revision")
    assert result["services"][0]["claimed_revision_matches"]
    assert not result["services"][0]["source_build_verified"]
    assert not result["live_runtime_verified"]


@pytest.mark.parametrize("image,digest", [("registry/demo:latest", IMAGE),
    ("registry/demo@sha256:abc", IMAGE), (IMAGE, "different")])
def test_bad_identity_rejected(image, digest):
    with pytest.raises(ValueError):
        audit({"services": {"catalog": {"image": image}}}, {"catalog": {"digest": digest}}, "revision")


def test_missing_record_rejected():
    with pytest.raises(ValueError):
        audit({"services": {"catalog": {"image": IMAGE}}}, {}, "revision")


def test_missing_label_stays_unknown():
    row = audit({"services": {"catalog": {"image": IMAGE}}},
        {"catalog": {"digest": IMAGE}}, "revision")["services"][0]
    assert row["claimed_revision"] is None
    assert not row["source_build_verified"]
