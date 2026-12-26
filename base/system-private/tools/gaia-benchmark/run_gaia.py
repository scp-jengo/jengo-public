"""
GAIA Benchmark runner for Jengo via Claude Code CLI.
Usage: python run_gaia.py [--level 1] [--limit 10] [--output results/run1.json]
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path


PROMPT_TEMPLATE = """\
You are solving a GAIA benchmark question. Use whatever tools you need \
(web search, code execution, file reading, math — anything).

Question: {question}{file_section}

Work through it step by step. At the very end of your response write EXACTLY:

FINAL ANSWER: <your answer>

Be precise: exact number, exact name, exact string as asked. \
No trailing punctuation unless it is part of the answer.\
"""

FILE_SECTION = "\n\nAttached file: {path}"


def extract_answer(output: str) -> str:
    match = re.search(r"FINAL ANSWER:\s*(.+)", output, re.IGNORECASE)
    return match.group(1).strip() if match else ""


def normalize(s: str) -> str:
    return re.sub(r"\s+", " ", s).lower().strip().rstrip(".")


import os
import shutil
CLAUDE_CMD = os.environ.get("CLAUDE_CMD") or shutil.which("claude") or "claude"


def run_claude(prompt: str, timeout: int = 240) -> tuple[str, float]:
    start = time.time()
    try:
        result = subprocess.run(
            [CLAUDE_CMD, "-p", "-", "--max-turns", "30"],
            input=prompt,
            capture_output=True,
            text=True,
            timeout=timeout,
            shell=False,
            encoding="utf-8",
        )
        elapsed = time.time() - start
        return result.stdout, elapsed
    except subprocess.TimeoutExpired:
        return "", timeout


def find_gaia_file(file_name: str, hf_cache_dir: Path) -> Path | None:
    """Search HuggingFace cache for a GAIA attachment file."""
    if not file_name:
        return None
    for p in hf_cache_dir.rglob(file_name):
        return p
    return None


def run_benchmark(level: int, limit: int, output_path: Path, skip: int = 0):
    print(f"Loading GAIA dataset (level {level}, limit {limit})...")
    try:
        from datasets import load_dataset
    except ImportError:
        print("ERROR: pip install datasets")
        sys.exit(1)

    try:
        ds = load_dataset("gaia-benchmark/GAIA", "2023_all")
    except Exception as e:
        print(f"ERROR loading dataset: {e}")
        print("\nMake sure you have:")
        print("  1. A HuggingFace account")
        print("  2. Accepted GAIA terms at https://huggingface.co/datasets/gaia-benchmark/GAIA")
        print("  3. Logged in: python -c \"from huggingface_hub import login; login()\"")
        sys.exit(1)

    val = ds["validation"]
    questions = [q for q in val if str(q["Level"]) == str(level)]
    questions = questions[skip:skip + limit]

    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    print(f"Running {len(questions)} Level-{level} questions...\n")

    # Find HF cache for file lookups
    import os
    hf_cache = Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface"))

    # Load existing results when resuming
    if skip > 0 and output_path.exists():
        with open(output_path, encoding="utf-8") as f:
            results = json.load(f)
        results = results[:skip]
    else:
        results = []
    correct = sum(r["correct"] for r in results)

    for i, item in enumerate(questions):
        q_short = item["Question"][:70].replace("\n", " ")
        print(f"[{i+1}/{len(questions)}] {q_short}...")

        # Build file section if attachment exists
        file_section = ""
        file_name = item.get("file_name", "") or ""
        if file_name:
            found = find_gaia_file(file_name, hf_cache)
            if found:
                file_section = FILE_SECTION.format(path=str(found))
            else:
                file_section = f"\n\n(Note: question references file '{file_name}' but it could not be located)"

        prompt = PROMPT_TEMPLATE.format(
            question=item["Question"],
            file_section=file_section,
        )

        output, elapsed = run_claude(prompt)
        predicted = extract_answer(output)
        expected = item["Final answer"]
        is_correct = normalize(predicted) == normalize(expected)

        if is_correct:
            correct += 1

        status = "OK" if is_correct else "XX"
        print(f"  [{status}] expected={expected!r}  got={predicted!r}  ({elapsed:.0f}s)")

        results.append({
            "task_id": item.get("task_id", f"q{i}"),
            "level": level,
            "question": item["Question"],
            "expected": expected,
            "predicted": predicted,
            "correct": is_correct,
            "elapsed_s": round(elapsed, 1),
            "file_name": file_name,
            "raw_output_tail": output[-800:] if output else "",
        })

        # Save incrementally so we don't lose progress
        output_path.write_text(json.dumps(results, indent=2, ensure_ascii=False), encoding="utf-8")

    score = correct / len(results) * 100 if results else 0
    print(f"\n{'='*50}")
    print(f"Score: {correct}/{len(results)} = {score:.1f}%  (Level {level})")
    print(f"Results saved to: {output_path}")
    return results


def main():
    parser = argparse.ArgumentParser(description="GAIA benchmark via Claude Code CLI")
    parser.add_argument("--level", type=int, default=1, choices=[1, 2, 3],
                        help="GAIA difficulty level (default: 1)")
    parser.add_argument("--limit", type=int, default=10,
                        help="Max questions to run (default: 10)")
    parser.add_argument("--output", type=str, default=None,
                        help="Output JSON path (default: results/run_L{level}.json)")
    parser.add_argument("--skip", type=int, default=0,
                        help="Skip first N questions (resume support)")
    args = parser.parse_args()

    output_path = Path(args.output) if args.output else \
        Path(__file__).parent / "results" / f"run_L{args.level}.json"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    run_benchmark(args.level, args.limit, output_path, skip=args.skip)


if __name__ == "__main__":
    main()
