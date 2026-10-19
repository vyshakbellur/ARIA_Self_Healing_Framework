import hashlib

import pytest

from scripts.analyze_incident_replay import verify_hashes


def test_hash_verification_detects_mutation(tmp_path):
    path = tmp_path / "artifact.json"
    path.write_text("original")
    hashes = {path.name: hashlib.sha256(path.read_bytes()).hexdigest()}
    verify_hashes(tmp_path, hashes)
    path.write_text("changed")
    with pytest.raises(ValueError, match="changed"):
        verify_hashes(tmp_path, hashes)


def test_hash_verification_rejects_escape(tmp_path):
    with pytest.raises(ValueError, match="escapes"):
        verify_hashes(tmp_path, {"../outside": "irrelevant"})
