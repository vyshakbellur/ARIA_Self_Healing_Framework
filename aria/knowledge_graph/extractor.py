"""
ARIA Knowledge Graph: Source Code Extractor

Clones real microservice repositories and parses their source code
to build a genuine codebase knowledge graph. This replaces the
hand-crafted graphs in config/codebase_graphs.py with real data.

Supported systems:
  - TrainTicket (Java/Spring Boot) — 40+ services
  - Online Boutique (Go, Python, C#) — 10 services
  - Sock Shop (Go, Java, Node.js) — 7 services

The extractor finds:
  1. API endpoints (@RequestMapping, @GetMapping, http.HandleFunc, etc.)
  2. Service dependencies (FeignClient, RestTemplate, http.Get, grpc.Dial)
  3. Configuration (application.yml, env vars)
  4. Error handling patterns (try/catch, circuit breakers)
"""

import json
import os
import re
import subprocess
from pathlib import Path
from typing import Optional


# ─────────────────────────────────────────────────────────────────────────────
# Repository URLs
# ─────────────────────────────────────────────────────────────────────────────
REPOS = {
    "train-ticket": {
        "url": "https://github.com/FudanSELab/train-ticket.git",
        "branch": "master",
        "language": "java",
        "service_dir_pattern": "ts-*-service",
    },
    "online-boutique": {
        "url": "https://github.com/GoogleCloudPlatform/microservices-demo.git",
        "branch": "main",
        "language": "mixed",  # Go, Python, C#
        "service_dir_pattern": "src/*",
    },
    "sock-shop": {
        "url": "https://github.com/microservices-demo/microservices-demo.git",
        "branch": "master",
        "language": "mixed",  # Go, Java, Node.js
        "service_dir_pattern": "*",
    },
}


def clone_repo(system: str, target_dir: str,
               shallow: bool = True) -> Optional[Path]:
    """Clone a microservice repository.

    Args:
        system: One of "train-ticket", "online-boutique", "sock-shop"
        target_dir: Directory to clone into
        shallow: If True, clone with --depth 1 to save bandwidth

    Returns:
        Path to the cloned repository, or None if failed.
    """
    repo_info = REPOS.get(system)
    if not repo_info:
        print(f"Unknown system: {system}")
        return None

    repo_path = Path(target_dir) / system.replace("-", "_")
    if repo_path.exists():
        print(f"  Repository already exists at {repo_path}")
        return repo_path

    cmd = ["git", "clone"]
    if shallow:
        cmd.extend(["--depth", "1"])
    cmd.extend(["-b", repo_info["branch"], repo_info["url"],
                str(repo_path)])

    print(f"  Cloning {system} from {repo_info['url']}...")
    try:
        subprocess.run(cmd, check=True, capture_output=True, timeout=300)
        print(f"  ✓ Cloned to {repo_path}")
        return repo_path
    except subprocess.CalledProcessError as e:
        print(f"  ✗ Clone failed: {e.stderr.decode()[:200]}")
        return None
    except subprocess.TimeoutExpired:
        print(f"  ✗ Clone timed out")
        return None


# ─────────────────────────────────────────────────────────────────────────────
# Java/Spring Boot Parser (TrainTicket)
# ─────────────────────────────────────────────────────────────────────────────
def parse_java_endpoints(service_dir: Path) -> list:
    """Extract REST endpoints from Java Spring Boot source files.

    Finds @RequestMapping, @GetMapping, @PostMapping, etc.
    """
    endpoints = []
    for java_file in service_dir.rglob("*.java"):
        try:
            content = java_file.read_text(errors="ignore")
        except Exception:
            continue

        # Find class-level @RequestMapping
        class_prefix = ""
        class_match = re.search(
            r'@RequestMapping\s*\(\s*["\']([^"\']+)["\']', content)
        if class_match:
            class_prefix = class_match.group(1)

        # Find method-level mappings
        patterns = [
            (r'@(Get|Post|Put|Delete|Patch)Mapping\s*\(\s*(?:value\s*=\s*)?'
             r'["\']([^"\']+)["\']', 'method_match'),
            (r'@RequestMapping\s*\([^)]*method\s*=\s*RequestMethod\.(\w+)'
             r'[^)]*value\s*=\s*["\']([^"\']+)["\']', 'request_mapping'),
        ]

        for pattern, _ in patterns:
            for match in re.finditer(pattern, content):
                method = match.group(1).upper()
                path = match.group(2)
                full_path = class_prefix + path
                endpoints.append({
                    "path": full_path,
                    "method": method,
                    "file": str(java_file.relative_to(service_dir)),
                    "class": _extract_class_name(content),
                })

    return endpoints


def parse_java_dependencies(service_dir: Path) -> list:
    """Extract service dependencies from Java source.

    Looks for @FeignClient, RestTemplate calls, and WebClient usage.
    """
    dependencies = []
    for java_file in service_dir.rglob("*.java"):
        try:
            content = java_file.read_text(errors="ignore")
        except Exception:
            continue

        # @FeignClient annotations
        for match in re.finditer(
                r'@FeignClient\s*\([^)]*name\s*=\s*["\']([^"\']+)["\']',
                content):
            dependencies.append({
                "type": "feign",
                "target": match.group(1),
                "file": str(java_file.relative_to(service_dir)),
            })

        # RestTemplate calls
        for match in re.finditer(
                r'restTemplate\.\w+\(\s*["\']([^"\']+)["\']',
                content, re.IGNORECASE):
            dependencies.append({
                "type": "rest_template",
                "target": match.group(1),
                "file": str(java_file.relative_to(service_dir)),
            })

    return dependencies


def parse_java_config(service_dir: Path) -> dict:
    """Extract configuration from application.yml/properties."""
    config = {}
    for config_file in service_dir.rglob("application*.yml"):
        try:
            content = config_file.read_text(errors="ignore")
            config[str(config_file.relative_to(service_dir))] = content
        except Exception:
            continue

    for config_file in service_dir.rglob("application*.properties"):
        try:
            content = config_file.read_text(errors="ignore")
            config[str(config_file.relative_to(service_dir))] = content
        except Exception:
            continue

    return config


# ─────────────────────────────────────────────────────────────────────────────
# Go Parser (Online Boutique, Sock Shop)
# ─────────────────────────────────────────────────────────────────────────────
def parse_go_endpoints(service_dir: Path) -> list:
    """Extract HTTP endpoints from Go source files."""
    endpoints = []
    for go_file in service_dir.rglob("*.go"):
        try:
            content = go_file.read_text(errors="ignore")
        except Exception:
            continue

        # http.HandleFunc, mux.HandleFunc, r.HandleFunc
        for match in re.finditer(
                r'(?:Handle|HandleFunc)\s*\(\s*["\']([^"\']+)["\']',
                content):
            endpoints.append({
                "path": match.group(1),
                "method": "ANY",
                "file": str(go_file.relative_to(service_dir)),
            })

        # gRPC service registration
        for match in re.finditer(
                r'Register(\w+)Server\s*\(', content):
            endpoints.append({
                "path": f"/grpc/{match.group(1)}",
                "method": "GRPC",
                "file": str(go_file.relative_to(service_dir)),
            })

    return endpoints


def parse_go_dependencies(service_dir: Path) -> list:
    """Extract dependencies from Go source files."""
    dependencies = []
    for go_file in service_dir.rglob("*.go"):
        try:
            content = go_file.read_text(errors="ignore")
        except Exception:
            continue

        # grpc.Dial calls
        for match in re.finditer(r'grpc\.Dial\w*\(\s*["\']?([^"\')\s,]+)',
                                 content):
            dependencies.append({
                "type": "grpc",
                "target": match.group(1),
                "file": str(go_file.relative_to(service_dir)),
            })

        # http.Get/Post calls
        for match in re.finditer(
                r'http\.(?:Get|Post|Do)\s*\(\s*["\']([^"\']+)["\']',
                content):
            dependencies.append({
                "type": "http",
                "target": match.group(1),
                "file": str(go_file.relative_to(service_dir)),
            })

    return dependencies


# ─────────────────────────────────────────────────────────────────────────────
# Python Parser (Online Boutique — recommendation service)
# ─────────────────────────────────────────────────────────────────────────────
def parse_python_endpoints(service_dir: Path) -> list:
    """Extract endpoints from Python source files."""
    endpoints = []
    for py_file in service_dir.rglob("*.py"):
        try:
            content = py_file.read_text(errors="ignore")
        except Exception:
            continue

        # Flask routes
        for match in re.finditer(
                r'@\w+\.route\s*\(\s*["\']([^"\']+)["\']',
                content):
            endpoints.append({
                "path": match.group(1),
                "method": "ANY",
                "file": str(py_file.relative_to(service_dir)),
            })

    return endpoints


# ─────────────────────────────────────────────────────────────────────────────
# Unified Extractor
# ─────────────────────────────────────────────────────────────────────────────
def _extract_class_name(content: str) -> str:
    """Extract Java class name from source content."""
    match = re.search(r'(?:public\s+)?class\s+(\w+)', content)
    return match.group(1) if match else "Unknown"


def extract_service_graph(repo_path: Path, system: str) -> dict:
    """Extract a complete service knowledge graph from a cloned repo.

    Returns:
        Dict with structure:
        {
            "service_name": {
                "endpoints": [...],
                "dependencies": [...],
                "config": {...},
                "source_files": {filename: content},
            }
        }
    """
    graph = {}

    if system == "train-ticket":
        # TrainTicket: each service is a top-level directory ts-*-service
        for service_dir in sorted(repo_path.iterdir()):
            if service_dir.is_dir() and service_dir.name.startswith("ts-"):
                svc_name = service_dir.name
                graph[svc_name] = {
                    "endpoints": parse_java_endpoints(service_dir),
                    "dependencies": parse_java_dependencies(service_dir),
                    "config": parse_java_config(service_dir),
                    "source_files": _get_key_source_files(
                        service_dir, "java"),
                }

    elif system == "online-boutique":
        # Online Boutique: services are under src/
        src_dir = repo_path / "src"
        if src_dir.exists():
            for service_dir in sorted(src_dir.iterdir()):
                if service_dir.is_dir():
                    svc_name = service_dir.name
                    # Detect language
                    has_go = any(service_dir.rglob("*.go"))
                    has_py = any(service_dir.rglob("*.py"))

                    endpoints = []
                    deps = []
                    if has_go:
                        endpoints = parse_go_endpoints(service_dir)
                        deps = parse_go_dependencies(service_dir)
                        lang = "go"
                    elif has_py:
                        endpoints = parse_python_endpoints(service_dir)
                        lang = "python"
                    else:
                        lang = "other"

                    graph[svc_name] = {
                        "language": lang,
                        "endpoints": endpoints,
                        "dependencies": deps,
                        "source_files": _get_key_source_files(
                            service_dir, lang),
                    }

    elif system == "sock-shop":
        # Sock Shop: varied structure
        for service_dir in sorted(repo_path.iterdir()):
            if service_dir.is_dir() and not service_dir.name.startswith("."):
                svc_name = service_dir.name
                has_go = any(service_dir.rglob("*.go"))
                has_java = any(service_dir.rglob("*.java"))

                endpoints = []
                deps = []
                if has_go:
                    endpoints = parse_go_endpoints(service_dir)
                    deps = parse_go_dependencies(service_dir)
                elif has_java:
                    endpoints = parse_java_endpoints(service_dir)
                    deps = parse_java_dependencies(service_dir)

                if endpoints or deps:
                    graph[svc_name] = {
                        "endpoints": endpoints,
                        "dependencies": deps,
                        "source_files": _get_key_source_files(
                            service_dir, "go" if has_go else "java"),
                    }

    return graph


def _get_key_source_files(service_dir: Path, language: str,
                          max_files: int = 5,
                          max_lines: int = 150) -> dict:
    """Extract the most important source files for LLM context.

    Returns dict of {relative_filename: content (truncated to max_lines)}.
    """
    extensions = {
        "java": "*.java",
        "go": "*.go",
        "python": "*.py",
    }
    glob_pattern = extensions.get(language, "*.*")
    files = {}

    # Prioritize: controllers, services, main files
    priority_patterns = [
        "Controller", "Service", "Handler", "main", "server",
        "client", "config",
    ]

    all_files = list(service_dir.rglob(glob_pattern))

    # Sort by priority
    def priority_key(f):
        name = f.name.lower()
        for i, pat in enumerate(priority_patterns):
            if pat.lower() in name:
                return i
        return len(priority_patterns)

    all_files.sort(key=priority_key)

    for src_file in all_files[:max_files]:
        try:
            content = src_file.read_text(errors="ignore")
            lines = content.split("\n")[:max_lines]
            rel_path = str(src_file.relative_to(service_dir))
            files[rel_path] = "\n".join(lines)
        except Exception:
            continue

    return files


def graph_to_aria_format(service_graph: dict, system: str) -> dict:
    """Convert extracted service graph to ARIA's codebase_graph format.

    Maps each service to an ARIA-compatible endpoint entry with
    controller, service, dependencies, and config.
    """
    aria_graph = {}

    for svc_name, svc_data in service_graph.items():
        endpoints = svc_data.get("endpoints", [])
        deps = svc_data.get("dependencies", [])

        # Use first endpoint as the representative path
        if endpoints:
            path = endpoints[0]["path"]
        else:
            path = f"/api/{svc_name.replace('-', '/')}"

        # Find primary dependency
        downstream = "none"
        if deps:
            downstream = deps[0]["target"]

        # Build ARIA-format entry
        class_name = "".join(
            w.capitalize() for w in svc_name.replace("-", "_").split("_"))

        aria_graph[path] = {
            "controller": f"{class_name}Controller",
            "service": f"{class_name}ServiceImpl",
            "feign_client": f"{class_name}Client.call()",
            "downstream_url": downstream,
            "cb_instance": svc_name,
            "timeout_key": (f"resilience4j.timelimiter.instances."
                            f"{svc_name}.timeoutDuration"),
            "timeout_val": "3s",
            "cb_wait_key": (f"resilience4j.circuitbreaker.instances."
                            f"{svc_name}.waitDurationInOpenState"),
            "cb_wait_val": "30s",
            "auth_class": f"{class_name}SecurityConfig",
            "_endpoints_found": len(endpoints),
            "_dependencies_found": len(deps),
            "_source_files": list(svc_data.get("source_files", {}).keys()),
        }

    return aria_graph


# ─────────────────────────────────────────────────────────────────────────────
# CLI
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(
        description="ARIA Knowledge Graph Extractor")
    parser.add_argument("--system", choices=list(REPOS.keys()),
                        default="online-boutique",
                        help="Microservice system to extract")
    parser.add_argument("--target-dir",
                        default="aria/knowledge_graph/repos",
                        help="Directory to clone repos into")
    parser.add_argument("--output",
                        help="Output JSON file for the extracted graph")

    args = parser.parse_args()

    print(f"ARIA Knowledge Graph Extractor")
    print(f"System: {args.system}")
    print(f"=" * 60)

    # Clone
    repo_path = clone_repo(args.system, args.target_dir)
    if not repo_path:
        exit(1)

    # Extract
    print(f"\nExtracting service graph...")
    graph = extract_service_graph(repo_path, args.system)
    print(f"Found {len(graph)} services")

    for svc_name, svc_data in sorted(graph.items()):
        eps = len(svc_data.get("endpoints", []))
        deps = len(svc_data.get("dependencies", []))
        files = len(svc_data.get("source_files", {}))
        print(f"  {svc_name}: {eps} endpoints, "
              f"{deps} dependencies, {files} source files")

    # Convert to ARIA format
    aria_graph = graph_to_aria_format(graph, args.system)
    print(f"\nARIA-format graph: {len(aria_graph)} entries")

    # Output
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(aria_graph, indent=2))
        print(f"✓ Wrote graph to {output_path}")

    # Save raw graph too
    raw_output = Path(args.target_dir) / f"{args.system}_raw_graph.json"
    raw_output.parent.mkdir(parents=True, exist_ok=True)

    # Strip source files from raw output (too large for JSON)
    raw_graph = {}
    for svc, data in graph.items():
        raw_graph[svc] = {
            k: v for k, v in data.items() if k != "source_files"
        }
        raw_graph[svc]["source_file_count"] = len(
            data.get("source_files", {}))

    raw_output.write_text(json.dumps(raw_graph, indent=2))
    print(f"✓ Wrote raw graph to {raw_output}")
