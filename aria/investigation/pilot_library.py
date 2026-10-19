"""Read-only, frozen public-lab documents for a small retrieval feasibility pilot.

No model-selected filesystem paths or evaluator access. This is scoped catalog
source access, not unrestricted repository investigation.
"""
import hashlib
import json
import subprocess
from pathlib import Path

from .mixed_observation import build_observation


class PilotLibrary:
    def __init__(self, documents):
        self._docs = {k: str(v).splitlines() for k, v in documents.items()}

    def catalog(self):
        return {k: {"lines": len(v), "sha256": hashlib.sha256("\n".join(v).encode()).hexdigest()}
                for k, v in sorted(self._docs.items())}

    def retrieve(self, operation, document, start_line, needle):
        if document not in self._docs or operation not in {"read", "search"}:
            raise ValueError("Unknown document or operation")
        lines = self._docs[document]
        if type(start_line) is not int or not 1 <= start_line <= len(lines) + 1:
            raise ValueError("Invalid one-based line")
        if not isinstance(needle, str) or len(needle) > 200:
            raise ValueError("Invalid literal search")
        if operation == "search" and not needle:
            raise ValueError("Search requires nonempty literal")
        selected = []
        cursor = start_line - 1
        while cursor < len(lines):
            value = {"line": cursor + 1, "text": lines[cursor]}
            if operation == "read" or needle in lines[cursor]:
                trial = {"document": document, "lines": selected + [value], "next_line": cursor + 2}
                if len(json.dumps(trial, ensure_ascii=True).encode()) > 5500:
                    if not selected:
                        raise ValueError("Single line exceeds tool bound; no truncation")
                    break
                selected.append(value)
            cursor += 1
            if len(selected) >= 60:
                break
        return {"document": document, "lines": selected,
                "next_line": cursor + 1 if cursor < len(lines) else None}


def build_library(capture: Path, repo: Path):
    observation = build_observation(capture)
    builds = json.loads((capture / "source-builds.json").read_text())
    return build_source_library(observation, builds, repo, legacy=True)


def build_source_library(observation, builds, repo: Path, *, legacy=False):
    observation = json.loads(json.dumps(observation))
    observation["limitations"] = [x for x in observation["limitations"]
                                   if x != "No source/Git evidence included yet."]
    observation["limitations"] += [
        "Source access is scoped to catalog build inputs and their immediate commit diffs.",
        "One authored laboratory fault; commit messages are original synthetic messages, not blinded.",
        "Build records are local observations, not signed deployment attestations."]
    documents = {"observation/" + k: json.dumps(v, indent=2, ensure_ascii=True)
                 for k, v in observation.items()}
    # Explicit projection: never expose build variant names, tags, evaluator checks,
    # raw image environment, assignment, or runner source to the agent.
    documents["deployments" if legacy else "build_provenance"] = json.dumps([
        {"revision": b["revision"], "image_id": b["image_inspect"]["Id"]}
        for b in builds], indent=2)
    if not legacy:
        documents['evidence_scope'] = ('Build provenance maps built images to source revisions; it does not establish deployment. '
            'Observed runtime records identify sampled running images. An image may have multiple recorded builds; '
            'retain all candidate mappings rather than infer uniqueness. Neither association alone establishes causality.')
    def git(*args):
        return subprocess.check_output(["git", "-C", str(repo), *args], text=True, timeout=10)
    for b in builds:
        revision = b["revision"]
        if len(revision) != 40 or any(c not in "0123456789abcdef" for c in revision):
            raise ValueError("Expected full immutable Git revision")
        documents["git/" + revision] = git("show", "--format=fuller", "--no-ext-diff", revision)
        for name in sorted(b["source_hashes"]):
            if name.startswith("/") or ".." in name.split("/"):
                raise ValueError("Invalid build source path")
            content = git("show", f"{revision}:src/product-catalog/{name}")
            if hashlib.sha256(content.encode()).hexdigest() != b["source_hashes"][name]:
                raise ValueError("Source does not match recorded build input")
            documents[f"source/{revision}/{name}"] = content
    return PilotLibrary(documents)
