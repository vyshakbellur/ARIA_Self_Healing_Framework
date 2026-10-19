"""Run the two frozen confirmatory models sequentially and record durable status."""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import UTC, datetime
from pathlib import Path


MODELS = (
    (
        "gemma3:4b",
        "sha256:a2af6cc3eb7fa8be8504abaf9b04e88f17a119ec3f04a3addf55f92841195f5a",
    ),
    (
        "qwen3:8b",
        "sha256:500a1f067a9f782620b40bee6f7b0c89e17ae61f686b92c24933e4ca4b2b8b41",
    ),
)

REPLICATION_MODELS = (
    ("gemma3:12b", "sha256:f4031aab637d1ffa37b42570452ae0e4fad0314754d17ded67322e4b95836f8a"),
)


def now() -> str:
    return datetime.now(UTC).isoformat()


def write_status(path: Path, value: dict[str, object]) -> None:
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def run_logged(command, *, repository: Path, environment: dict, log_path: Path):
    """Keep child output independent of the interactive terminal lifetime."""
    with log_path.open("x", encoding="utf-8") as log:
        return subprocess.run(command, cwd=repository, check=False, env=environment,
                              stdout=log, stderr=subprocess.STDOUT)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--output-directory", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--data-root", type=Path)
    parser.add_argument("--model", choices=[m[0] for m in MODELS + REPLICATION_MODELS])
    arguments = parser.parse_args()

    repository = arguments.repository.resolve()
    output_directory = arguments.output_directory.resolve()
    data_root = (arguments.data_root or repository / "aria_live/data/rcaeval_parquet").resolve()
    output_directory.mkdir(parents=True, exist_ok=arguments.resume)
    status_path = output_directory / "supervisor-status.json"
    prior_status = None
    if arguments.resume and status_path.exists():
        prior_status = json.loads(status_path.read_text(encoding="utf-8"))
    status: dict[str, object] = {
        "started_at": now(),
        "state": "running",
        "models": [],
        "pid": os.getpid(),
    }
    if prior_status is not None:
        status["prior_execution"] = prior_status
    write_status(status_path, status)

    selected_models = (tuple(m for m in MODELS + REPLICATION_MODELS if m[0] == arguments.model)
                       if arguments.model else MODELS)
    for model, digest in selected_models:
        with urllib.request.urlopen("http://localhost:11434/api/version", timeout=10) as response:
            runtime = json.load(response)["version"]
        with urllib.request.urlopen("http://localhost:11434/api/tags", timeout=10) as response:
            installed_models = json.load(response)["models"]
        actual_digest = next((item["digest"] for item in installed_models
                              if item["name"] == model), None)
        if runtime != "0.31.1" or actual_digest != digest.removeprefix("sha256:"):
            status.update(state="failed", finished_at=now(),
                          error=f"runtime/model identity mismatch for {model}")
            write_status(status_path, status)
            raise ValueError(status["error"])
        model_status: dict[str, object] = {
            "model": model,
            "model_digest": digest,
            "started_at": now(),
            "state": "running",
        }
        status["models"].append(model_status)
        status["active_model"] = model
        write_status(status_path, status)
        model_slug = model.replace(":", "-")
        existing_specs = list(
            output_directory.glob(f"confirmatory-{model_slug}-*.spec.json")
        )
        if arguments.resume and existing_specs:
            if len(existing_specs) != 1:
                raise ValueError(f"expected one stored specification for {model}")
            command = (
                sys.executable,
                str(repository / "scripts/resume_context_fidelity_from_spec.py"),
                "--repository",
                str(repository),
                "--data-root",
                str(data_root),
                "--spec",
                str(existing_specs[0]),
                "--output-directory",
                str(output_directory),
            )
        else:
            command = (
                sys.executable,
                "-m",
                "aria.experiments.cli",
                "--repository",
                str(repository),
                "--data-root",
                str(data_root),
                "--selection",
                "confirmatory",
                "--model",
                model,
                "--model-digest",
                digest,
                "--runtime-version",
                "0.31.1",
                "--output-directory",
                str(output_directory),
            )
        environment = dict(os.environ)
        existing_pythonpath = environment.get("PYTHONPATH")
        environment["PYTHONPATH"] = (
            f"{repository}{os.pathsep}{existing_pythonpath}"
            if existing_pythonpath
            else str(repository)
        )
        log_path = output_directory / f"{model_slug}-{os.getpid()}.execution.log"
        model_status["log_path"] = str(log_path)
        write_status(status_path, status)
        completed = run_logged(command, repository=repository, environment=environment,
                               log_path=log_path)
        model_status["finished_at"] = now()
        model_status["returncode"] = completed.returncode
        model_status["state"] = "complete" if completed.returncode == 0 else "failed"
        write_status(status_path, status)
        if completed.returncode != 0:
            status["state"] = "failed"
            status["finished_at"] = now()
            write_status(status_path, status)
            return completed.returncode

    status.pop("active_model", None)
    status["state"] = "complete"
    status["finished_at"] = now()
    write_status(status_path, status)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
