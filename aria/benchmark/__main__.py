"""Allow running aria.benchmark as a module: python3 -m aria.benchmark"""
import argparse
import os
import sys

sys.path.insert(0, str(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))

from aria.benchmark import run_experiments

if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="ARIA Benchmark Runner on RCAEval Dataset")
    parser.add_argument("--data-dir", required=True)
    parser.add_argument("--experiments", nargs="+", default=["E1", "E2"])
    parser.add_argument("--output-dir", default="aria_benchmark_results")
    parser.add_argument("--llm-provider", default="ollama",
                        choices=["gemini", "openai", "ollama"])
    parser.add_argument("--llm-api-key")
    parser.add_argument("--llm-model")
    parser.add_argument("--max-cases", type=int)

    args = parser.parse_args()

    api_key = args.llm_api_key or os.environ.get(
        "GOOGLE_API_KEY", os.environ.get("OPENAI_API_KEY"))

    run_experiments(
        data_dir=args.data_dir,
        experiments=args.experiments,
        output_dir=args.output_dir,
        llm_provider=args.llm_provider,
        llm_api_key=api_key,
        llm_model=args.llm_model,
        max_cases=args.max_cases,
    )
