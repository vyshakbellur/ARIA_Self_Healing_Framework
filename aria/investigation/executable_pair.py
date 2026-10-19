"""Small synthetic executable mechanism control; not a microservice deployment.

Only module-owned source constants are executed. No model-supplied code or commands.
Availability is host capture time. Source revisions are content hashes, not Git SHAs.
"""
from datetime import datetime, timezone
from hashlib import sha256
import json
import subprocess
import sys

from .incident_snapshot import build_snapshot


PRODUCERS = {
    "normal": "def produce():\n    return {'quantity': 2}\n",
    "negative": "def produce():\n    return {'quantity': -2}\n",
}
VALIDATORS = {
    "normal": "def accept(item):\n    return item['quantity'] > 0\n",
    "inverted": "def accept(item):\n    return item['quantity'] < 0\n",
    "bypass": "def accept(item):\n    return True\n",
}
DRIVER = """
import json
item = produce()
accepted = accept(item)
print(json.dumps({'producer_output': item, 'validator_accepted': accepted,
                  'response': {'result': 'accepted' if accepted else 'rejected'}}))
"""
REQUIREMENT = (
    "This test journey requests two items. The producer must emit quantity 2. "
    "The validator must accept positive quantities and reject nonpositive quantities. "
    "Successful recovery must fulfill the requested quantity; accepting invalid data "
    "is not recovery.\n"
)


def execute(producer="normal", validator="normal", *, incident_id="development"):
    if producer not in PRODUCERS or validator not in VALIDATORS:
        raise ValueError("unknown module-owned implementation")
    source = PRODUCERS[producer] + VALIDATORS[validator] + DRIVER
    started = datetime.now(timezone.utc)
    run = subprocess.run([sys.executable, "-I", "-c", source], capture_output=True,
                         timeout=5, check=True)
    captured = datetime.now(timezone.utc)
    observation = json.loads(run.stdout)
    sources = {
        "snapshot:producer.py": PRODUCERS[producer].encode(),
        "snapshot:validator.py": VALIDATORS[validator].encode(),
        "snapshot:execution.json": run.stdout,
        "snapshot:driver.py": DRIVER.encode(),
        "snapshot:requirement.txt": REQUIREMENT.encode(),
    }
    rows = []
    for index, (uri, payload) in enumerate(sources.items()):
        service = "producer" if uri.endswith("producer.py") else (
            "validator" if uri.endswith("validator.py") else "journey")
        rows.append(dict(evidence_id=f"e{index+1}", incident_id=incident_id,
            environment="isolated-process-lab", source_uri=uri,
            source_sha256=sha256(payload).hexdigest(),
            payload_kind="source" if uri.endswith(".py") else (
                "requirement" if uri.endswith(".txt") else "execution"),
            service=service, revision="sha256:" + sha256(payload).hexdigest()
                if uri.endswith(".py") else "unknown",
            cohort="development", event_time=started.isoformat(),
            available_at=captured.isoformat(), completeness="complete",
            start_byte=0, end_byte=len(payload), exposure="observation"))
    packet = build_snapshot(rows, sources, incident_id=incident_id,
                            environment="isolated-process-lab", cutoff=captured)
    # Independent host assertions; never included in the visible packet.
    quantity = observation["producer_output"]["quantity"]
    accepted = observation["validator_accepted"]
    return {"packet": packet, "observation": observation,
            "execution_sha256": sha256(source.encode()).hexdigest(),
            "oracle": {"business_invariant": not accepted or quantity > 0,
                       "journey_recovered": accepted and quantity == 2}}
