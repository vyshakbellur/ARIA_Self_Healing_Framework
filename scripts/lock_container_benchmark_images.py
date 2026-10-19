"""Record pulled OCI metadata and produce a digest-locked local lab Compose file."""
import json
import os
import subprocess

from scripts.prepare_container_benchmark import LAB, REVISION


def main():
    env = {**os.environ, "DOCKER_CONTEXT": "colima-aria-benchmark"}
    config = json.loads((LAB / "compose.json").read_text())
    records = {}
    for name, service in config["services"].items():
        image = service["image"]
        info = json.loads(subprocess.check_output(["docker", "image", "inspect", image], env=env))[0]
        repository = image.rsplit(":", 1)[0]
        digest = next(x for x in info["RepoDigests"] if x.startswith(repository + "@sha256:"))
        labels = info.get("Config", {}).get("Labels") or {}
        source_revision = labels.get("org.opencontainers.image.revision")
        records[name] = {"requested_tag": image, "digest": digest, "image_id": info["Id"],
                         "architecture": info["Architecture"], "labels": labels,
                         "source_revision_matches_checkout": source_revision == REVISION,
                         "source_revision_label_present": source_revision is not None}
        service["image"] = digest
    for filename, value in (("images.json", records), ("compose.locked.json", config)):
        with (LAB / filename).open("x") as stream:
            json.dump(value, stream, indent=2)
    print(json.dumps({name: {"image": r["digest"],
                            "revision_match": r["source_revision_matches_checkout"],
                            "revision_label_present": r["source_revision_label_present"]}
                      for name, r in records.items()}, indent=2))


if __name__ == "__main__":
    main()
