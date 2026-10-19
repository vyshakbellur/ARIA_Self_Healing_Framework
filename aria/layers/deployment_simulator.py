"""
ARIA Layer 3c: Deployment Simulator

Maps real git commits from public repos to RCAEval fault cases,
creating realistic deployment windows for change-aware RCA testing.

For each fault case:
  - Selects 1 CAUSAL commit (touches the ground-truth root cause service)
  - Selects 2-4 DECOY commits (touches other services — noise)
  - Optionally selects MISLEADING commits (looks suspicious but wrong service)

This is the "mock" layer — real git diffs + real telemetry,
synthetic correlation. Like unit tests with mocks.
"""

import random
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

from aria.layers.git_change_extractor import (
    CommitInfo,
    extract_scored_commits,
    get_recent_commits,
    get_commit_diff,
    map_files_to_services,
    score_diff_risk,
)


@dataclass
class DeploymentWindow:
    """A simulated deployment window for a fault case."""
    case_name: str
    system: str
    ground_truth_service: str
    causal_commit: Optional[CommitInfo]    # Commit that "caused" the fault
    decoy_commits: list[CommitInfo]        # Other service changes (noise)
    all_commits: list[CommitInfo]          # Combined, shuffled
    condition: str                          # "causal", "decoy_only", "misleading"


def build_commit_pool(
    repo_path: Path,
    system: str,
    n: int = 50,
) -> dict[str, list[CommitInfo]]:
    """
    Build a pool of real commits indexed by service name.

    Returns: {service_name: [CommitInfo, ...]}
    """
    raw_commits = get_recent_commits(repo_path, n=n)
    pool: dict[str, list[CommitInfo]] = {}

    for c in raw_commits:
        if c["message"].startswith("Merge"):
            continue

        diff = get_commit_diff(repo_path, c["sha"])
        if not diff:
            continue

        services = map_files_to_services(c["files"], system)
        if not services:
            continue

        risk, factors = score_diff_risk(diff, c["files"])

        info = CommitInfo(
            sha=c["sha"][:8],
            author=c["author"],
            date=c["date"],
            message=c["message"][:120],
            files_changed=tuple(c["files"][:10]),
            services_touched=tuple(services),
            diff_summary=diff[:800],
            risk_score=risk,
            risk_factors=tuple(factors),
        )

        for svc in services:
            pool.setdefault(svc, []).append(info)

    print(f"  Commit pool for {system}: "
          f"{sum(len(v) for v in pool.values())} entries "
          f"across {len(pool)} services")
    return pool


def create_deployment_window(
    pool: dict[str, list[CommitInfo]],
    ground_truth_service: str,
    condition: str = "causal",
    n_decoys: int = 3,
    case_name: str = "",
    system: str = "",
) -> DeploymentWindow:
    """
    Create a simulated deployment window.

    Conditions:
      - "causal": 1 causal commit (touches ground truth service) + decoys
      - "decoy_only": Only decoy commits (NO commit for root cause service)
      - "misleading": Decoy commits with 1 high-risk commit for WRONG service
    """
    # Normalize service name for matching
    gt_normalized = ground_truth_service.lower().replace("-", "").replace("_", "")

    # Find causal commits (touch the ground truth service)
    causal_candidates = []
    for svc_name, commits in pool.items():
        svc_norm = svc_name.lower().replace("-", "").replace("_", "")
        if gt_normalized in svc_norm or svc_norm in gt_normalized:
            causal_candidates.extend(commits)

    # Find decoy commits (touch OTHER services)
    decoy_candidates = []
    for svc_name, commits in pool.items():
        svc_norm = svc_name.lower().replace("-", "").replace("_", "")
        if gt_normalized not in svc_norm and svc_norm not in gt_normalized:
            decoy_candidates.extend(commits)

    # Deduplicate by SHA
    seen_shas = set()
    unique_causal = []
    for c in causal_candidates:
        if c.sha not in seen_shas:
            seen_shas.add(c.sha)
            unique_causal.append(c)

    unique_decoys = []
    for c in decoy_candidates:
        if c.sha not in seen_shas:
            seen_shas.add(c.sha)
            unique_decoys.append(c)

    # Build window based on condition
    causal_commit = None
    decoys = []

    if condition == "causal":
        # Pick 1 causal + n decoys
        if unique_causal:
            causal_commit = random.choice(unique_causal)
        decoys = random.sample(unique_decoys,
                               min(n_decoys, len(unique_decoys)))

    elif condition == "decoy_only":
        # Only decoys — no commit for the root cause service
        causal_commit = None
        decoys = random.sample(unique_decoys,
                               min(n_decoys + 1, len(unique_decoys)))

    elif condition == "misleading":
        # High-risk decoy for wrong service + normal decoys
        causal_commit = None
        # Find the highest-risk decoy
        sorted_decoys = sorted(unique_decoys,
                               key=lambda c: c.risk_score, reverse=True)
        if sorted_decoys:
            # Take the most suspicious-looking wrong commit
            misleading = sorted_decoys[0]
            other_decoys = random.sample(
                sorted_decoys[1:],
                min(n_decoys, len(sorted_decoys) - 1)
            )
            decoys = [misleading] + other_decoys
        else:
            decoys = []

    # Combine and shuffle
    all_commits = list(decoys)
    if causal_commit:
        all_commits.append(causal_commit)
    random.shuffle(all_commits)

    return DeploymentWindow(
        case_name=case_name,
        system=system,
        ground_truth_service=ground_truth_service,
        causal_commit=causal_commit,
        decoy_commits=decoys,
        all_commits=all_commits,
        condition=condition,
    )
