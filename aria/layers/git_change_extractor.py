"""
ARIA Layer 3c: Git Change Extractor

Extracts recent code changes from git repositories to correlate
with runtime anomalies. Implements the deterministic-first pattern
from the Guardian Paradigm:

  Layer 3c-α: Deterministic change risk scorer (no LLM)
  Layer 3c-β: Change context injection into LLM prompt
  Layer 3c-γ: Independent verifier (commit ↔ service match)

Supports: Online Boutique (Go/Python/C#), Sock Shop (Go/Java/Node),
          TrainTicket (Java/Spring Boot)
"""

import os
import re
import subprocess
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional


# ─────────────────────────────────────────────────────────────────────────────
# Data Structures
# ─────────────────────────────────────────────────────────────────────────────

@dataclass(frozen=True)
class CommitInfo:
    sha: str
    author: str
    date: str
    message: str
    files_changed: tuple[str, ...]
    services_touched: tuple[str, ...]
    diff_summary: str        # Condensed diff (key lines only)
    risk_score: float        # Deterministic risk score (0.0 - 1.0)
    risk_factors: tuple[str, ...]  # What contributed to the score


@dataclass(frozen=True)
class ChangeAudit:
    """Layer 3c forensic audit stamp (Guardian Principle 4)."""
    commits_analyzed: int
    commits_injected: int    # After deterministic filtering
    deterministic_scores: dict  # {sha: score}
    llm_attribution: Optional[str]  # Commit SHA the LLM blamed
    verifier_confirmed: bool
    elapsed_ms: float


# ─────────────────────────────────────────────────────────────────────────────
# Service-to-path mapping for each system
# ─────────────────────────────────────────────────────────────────────────────

SERVICE_PATH_MAP = {
    "online-boutique": {
        "adservice": ["src/adservice/"],
        "cartservice": ["src/cartservice/"],
        "checkoutservice": ["src/checkoutservice/"],
        "currencyservice": ["src/currencyservice/"],
        "emailservice": ["src/emailservice/"],
        "frontend": ["src/frontend/"],
        "loadgenerator": ["src/loadgenerator/"],
        "paymentservice": ["src/paymentservice/"],
        "productcatalogservice": ["src/productcatalogservice/"],
        "recommendationservice": ["src/recommendationservice/"],
        "shippingservice": ["src/shippingservice/"],
    },
    "sock-shop": {
        # Sock Shop is a monorepo with services as git submodules.
        # The main repo has deploy configs — match by service name in paths.
        "carts": ["deploy/", "carts"],
        "catalogue": ["deploy/", "catalogue"],
        "front-end": ["deploy/", "front-end"],
        "orders": ["deploy/", "orders"],
        "payment": ["deploy/", "payment"],
        "queue-master": ["deploy/", "queue-master"],
        "shipping": ["deploy/", "shipping"],
        "user": ["deploy/", "user"],
    },
    "train-ticket": {
        # TrainTicket uses ts-*-service naming convention
        # We dynamically match any ts-*-service directory
    },
}

# Repo URLs
REPO_URLS = {
    "online-boutique": "https://github.com/GoogleCloudPlatform/microservices-demo.git",
    "sock-shop": "https://github.com/microservices-demo/microservices-demo.git",
    "train-ticket": "https://github.com/FudanSELab/train-ticket.git",
}


# ─────────────────────────────────────────────────────────────────────────────
# Layer 3c-α: Deterministic Change Risk Scorer (Cedar Pattern)
# ─────────────────────────────────────────────────────────────────────────────

# Risk patterns — regex-based, zero LLM involvement
RISK_PATTERNS = [
    # HIGH risk: API surface changes
    (re.compile(r'@(RequestMapping|GetMapping|PostMapping|PutMapping|DeleteMapping)',
                re.IGNORECASE), 0.4, "api_endpoint_change"),
    (re.compile(r'(http\.HandleFunc|http\.Handle|mux\.Handle|router\.(GET|POST|PUT|DELETE))',
                re.IGNORECASE), 0.4, "api_endpoint_change"),
    (re.compile(r'(grpc\.Dial|grpc\.NewServer|RegisterServer)'), 0.4, "grpc_change"),

    # HIGH risk: Timeout/retry/circuit breaker changes
    (re.compile(r'(timeout|Timeout|TIMEOUT)\s*[:=]'), 0.35, "timeout_change"),
    (re.compile(r'(retry|Retry|RETRY|retries)\s*[:=]'), 0.3, "retry_change"),
    (re.compile(r'(circuit[_-]?breaker|CircuitBreaker)'), 0.35, "circuit_breaker_change"),

    # MEDIUM risk: Error handling
    (re.compile(r'(catch|except|rescue|on_error|errgroup)'), 0.2, "error_handling_change"),
    (re.compile(r'(raise|throw|panic)\b'), 0.2, "exception_change"),

    # MEDIUM risk: Dependency/config changes
    (re.compile(r'(import |require\(|from .* import)'), 0.15, "dependency_change"),
    (re.compile(r'\.(yml|yaml|properties|env|json)$'), 0.15, "config_file_change"),
    (re.compile(r'(connection[_-]?pool|max[_-]?connections|pool[_-]?size)'), 0.25,
     "connection_pool_change"),

    # LOW risk: Logging/metrics (usually benign)
    (re.compile(r'(log\.|logger\.|logging\.|console\.)'), 0.05, "logging_change"),
    (re.compile(r'(metric|counter|histogram|gauge)'), 0.05, "metrics_change"),
]

# Files to skip entirely (no RCA value)
SKIP_PATTERNS = [
    re.compile(r'(test_|_test\.|Test\.java|\.test\.|spec\.)'),
    re.compile(r'(README|LICENSE|CHANGELOG|\.md$)', re.IGNORECASE),
    re.compile(r'(Makefile|Dockerfile|docker-compose|\.dockerignore)'),
    re.compile(r'(\.(gitignore|editorconfig|prettierrc))'),
    re.compile(r'(vendor/|node_modules/|__pycache__/)'),
]


def should_skip_file(filepath: str) -> bool:
    """Return True if this file has no RCA value (tests, docs, etc.)."""
    return any(p.search(filepath) for p in SKIP_PATTERNS)


def score_diff_risk(diff_text: str, files: list[str]) -> tuple[float, list[str]]:
    """
    Deterministic risk scoring — NO LLM.
    Returns (risk_score, list_of_risk_factors).

    Implements Cedar policy pattern: deterministic rules decide
    validation depth BEFORE the LLM sees anything.
    """
    risk = 0.0
    factors = []

    # Filter out skip files
    meaningful_files = [f for f in files if not should_skip_file(f)]
    if not meaningful_files:
        return 0.0, ["all_files_skipped"]

    for pattern, weight, factor_name in RISK_PATTERNS:
        if pattern.search(diff_text):
            risk += weight
            factors.append(factor_name)

    # Bonus: Large diffs are riskier
    lines_changed = diff_text.count('\n')
    if lines_changed > 100:
        risk += 0.1
        factors.append("large_diff")

    return min(risk, 1.0), factors


# ─────────────────────────────────────────────────────────────────────────────
# Git Operations
# ─────────────────────────────────────────────────────────────────────────────

def clone_repo_full(system: str, target_dir: str) -> Optional[Path]:
    """Clone with full history (NOT --depth 1)."""
    url = REPO_URLS.get(system)
    if not url:
        return None

    repo_path = Path(target_dir) / system
    if repo_path.exists():
        print(f"  ✓ Repo exists: {repo_path}")
        return repo_path

    print(f"  Cloning {system} (full history)...")
    try:
        subprocess.run(
            ["git", "clone", url, str(repo_path)],
            check=True, capture_output=True, timeout=600
        )
        print(f"  ✓ Cloned to {repo_path}")
        return repo_path
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired) as e:
        print(f"  ✗ Clone failed: {e}")
        return None


def get_recent_commits(
    repo_path: Path,
    n: int = 20,
    since: Optional[str] = None,
) -> list[dict]:
    """Get the N most recent commits with file lists."""
    cmd = ["git", "-C", str(repo_path), "log",
           f"-{n}", "--pretty=format:%H|%an|%ai|%s", "--name-only"]
    if since:
        cmd.append(f"--since={since}")

    try:
        result = subprocess.run(cmd, capture_output=True, text=True,
                                check=True, timeout=30)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return []

    commits = []
    current = None

    for line in result.stdout.split('\n'):
        if '|' in line and len(line.split('|')) == 4:
            if current:
                commits.append(current)
            parts = line.split('|')
            current = {
                "sha": parts[0],
                "author": parts[1],
                "date": parts[2],
                "message": parts[3],
                "files": [],
            }
        elif line.strip() and current:
            current["files"].append(line.strip())

    if current:
        commits.append(current)

    return commits


def get_commit_diff(repo_path: Path, sha: str,
                    max_lines: int = 150) -> str:
    """Get condensed diff for a commit (key lines only)."""
    try:
        result = subprocess.run(
            ["git", "-C", str(repo_path), "diff",
             f"{sha}~1..{sha}", "--stat", "-p",
             "--diff-filter=AMCR"],
            capture_output=True, text=True, check=True, timeout=15
        )
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return ""

    # Condense: keep only +/- lines and file headers
    lines = []
    for line in result.stdout.split('\n'):
        if line.startswith('diff --git') or line.startswith('---') or \
           line.startswith('+++') or line.startswith('+') or \
           line.startswith('-'):
            lines.append(line)
        if len(lines) >= max_lines:
            lines.append(f"... ({len(result.stdout.split(chr(10)))} total lines)")
            break

    return '\n'.join(lines)


def map_files_to_services(files: list[str], system: str) -> list[str]:
    """Map changed files to service names."""
    services = set()
    path_map = SERVICE_PATH_MAP.get(system, {})

    for filepath in files:
        # TrainTicket: dynamic matching
        if system == "train-ticket":
            match = re.match(r'(ts-[a-z-]+-service)', filepath)
            if match:
                services.add(match.group(1))
            continue

        # Sock Shop: keyword matching in filepath
        if system == "sock-shop":
            fp_lower = filepath.lower()
            for svc_name in path_map:
                if svc_name in fp_lower:
                    services.add(svc_name)
            continue

        # Static mapping for other systems
        for svc_name, paths in path_map.items():
            if any(filepath.startswith(p) for p in paths):
                services.add(svc_name)

    return sorted(services)


# ─────────────────────────────────────────────────────────────────────────────
# Full Pipeline: Extract + Score + Filter
# ─────────────────────────────────────────────────────────────────────────────

def extract_scored_commits(
    repo_path: Path,
    system: str,
    n: int = 20,
    risk_threshold: float = 0.3,
) -> list[CommitInfo]:
    """
    Full Layer 3c-α pipeline:
    1. Get recent commits
    2. Score each deterministically
    3. Filter by risk threshold

    Returns only commits above the threshold (to inject into LLM).
    """
    raw_commits = get_recent_commits(repo_path, n=n)
    scored = []

    for c in raw_commits:
        # Skip merge commits
        if c["message"].startswith("Merge"):
            continue

        # Get diff
        diff = get_commit_diff(repo_path, c["sha"])
        if not diff:
            continue

        # Map files to services
        services = map_files_to_services(c["files"], system)
        if not services:
            continue

        # Score risk
        risk, factors = score_diff_risk(diff, c["files"])

        scored.append(CommitInfo(
            sha=c["sha"][:8],
            author=c["author"],
            date=c["date"],
            message=c["message"][:120],
            files_changed=tuple(c["files"][:10]),
            services_touched=tuple(services),
            diff_summary=diff[:800],
            risk_score=risk,
            risk_factors=tuple(factors),
        ))

    # Sort by risk (highest first), filter by threshold
    scored.sort(key=lambda x: x.risk_score, reverse=True)

    above = [c for c in scored if c.risk_score >= risk_threshold]
    below = [c for c in scored if c.risk_score < risk_threshold]

    print(f"  Commits analyzed: {len(scored)}")
    print(f"  Above threshold ({risk_threshold}): {len(above)}")
    print(f"  Below threshold (skipped): {len(below)}")

    return above


# ─────────────────────────────────────────────────────────────────────────────
# Layer 3c-γ: Independent Verifier (Guardian Principle 3)
# ─────────────────────────────────────────────────────────────────────────────

def verify_attribution(
    llm_service: str,
    llm_commit_sha: Optional[str],
    commits: list[CommitInfo],
    fault_type: str,
) -> tuple[bool, str]:
    """
    Independent verification — checks commit ↔ service match
    WITHOUT relying on LLM reasoning.

    Returns (confirmed: bool, reason: str).
    """
    if not llm_commit_sha or llm_commit_sha == "null":
        return False, "no_commit_attributed"

    # Find the commit
    matching = [c for c in commits if c.sha == llm_commit_sha[:8]]
    if not matching:
        return False, f"commit_{llm_commit_sha}_not_found"

    commit = matching[0]

    # Check 1: Does the commit actually touch the blamed service?
    svc_normalized = llm_service.lower().replace("-", "").replace("_", "")
    touched = [s.lower().replace("-", "").replace("_", "") for s in commit.services_touched]

    if not any(svc_normalized in t or t in svc_normalized for t in touched):
        return False, f"commit_touches_{commit.services_touched}_not_{llm_service}"

    # Check 2: Do the risk factors match the fault type?
    fault_risk_map = {
        "DELAY": {"timeout_change", "retry_change", "circuit_breaker_change"},
        "CPU": {"api_endpoint_change", "large_diff"},
        "MEM": {"connection_pool_change", "dependency_change"},
        "LOSS": {"error_handling_change", "exception_change", "grpc_change"},
        "DISK": {"config_file_change", "large_diff"},
    }

    expected_factors = fault_risk_map.get(fault_type, set())
    actual_factors = set(commit.risk_factors)
    overlap = expected_factors & actual_factors

    if overlap:
        return True, f"confirmed: commit touches {llm_service}, risk factors match: {overlap}"
    else:
        # Partial match: right service, but risk factors don't align
        return True, f"partial: commit touches {llm_service}, risk factors {actual_factors} don't match fault {fault_type}"


# ─────────────────────────────────────────────────────────────────────────────
# Prompt Builder: Format changes for LLM injection
# ─────────────────────────────────────────────────────────────────────────────

def format_changes_for_prompt(commits: list[CommitInfo]) -> str:
    """Format scored commits for injection into the LLM RCA prompt."""
    if not commits:
        return "No recent deployment changes found."

    lines = [f"Recent deployments ({len(commits)} changes since last stable release):\n"]

    for i, c in enumerate(commits, 1):
        services_str = ", ".join(c.services_touched)
        lines.append(f"  Change {i}: [{c.sha}] {c.message}")
        lines.append(f"    Services modified: {services_str}")
        lines.append(f"    Risk score: {c.risk_score:.2f} "
                     f"({', '.join(c.risk_factors)})")
        # Include condensed diff (first 300 chars)
        if c.diff_summary:
            diff_preview = c.diff_summary[:300].replace('\n', '\n    ')
            lines.append(f"    Key changes:\n    {diff_preview}")
        lines.append("")

    return '\n'.join(lines)
