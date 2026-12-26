"""Command-line interface for DF Measurement Engine."""

import click
import json
from pathlib import Path
from typing import Optional

from .measurer import DFMeasurer, measure_df


@click.group()
@click.version_option(version="0.1.0")
def main():
    """DF Measurement Engine - Measure degrees of freedom in behavioral systems."""
    pass


@main.command()
@click.option("--prompt", "-p", required=True, help="Input prompt to measure")
@click.option("--provider", default="openai", help="LLM provider (openai, anthropic, ollama)")
@click.option("--model", default="gpt-4o", help="Model name")
@click.option("--samples", "-n", default=50, help="Number of responses to sample")
@click.option("--temperature", "-t", default=0.8, help="Sampling temperature (0.0-2.0)")
@click.option("--clustering", default="dbscan", help="Clustering method (dbscan, kmeans, hierarchical)")
@click.option("--output", "-o", type=click.Path(), help="Save result to JSON file")
@click.option("--verbose", "-v", is_flag=True, help="Show detailed output")
def measure(
    prompt: str,
    provider: str,
    model: str,
    samples: int,
    temperature: float,
    clustering: str,
    output: Optional[str],
    verbose: bool
):
    """Measure DF for a single prompt."""
    click.echo(f"Measuring DF for prompt: '{prompt[:60]}...'")
    click.echo(f"Provider: {provider} ({model})")
    click.echo(f"Samples: {samples}, Temperature: {temperature}")
    click.echo()

    # Measure DF
    measurer = DFMeasurer(
        provider=provider,
        model=model,
        clustering_method=clustering
    )
    result = measurer.measure(
        prompt=prompt,
        n_samples=samples,
        temperature=temperature,
        include_responses=verbose
    )

    # Display result
    click.echo("=" * 60)
    click.echo(f"DF Score: {result.df_score:.3f} bits")
    click.echo(f"Num Actions: {result.num_actions}")
    click.echo(f"Uncertainty: {result.uncertainty:.3f}")
    click.echo(f"Cluster Quality: {result.cluster_quality:.3f}")
    click.echo("=" * 60)

    if verbose:
        click.echo("\nAction Distribution:")
        for action, prob in sorted(result.action_distribution.items(), key=lambda x: -x[1]):
            click.echo(f"  {action}: {prob:.3f}")

        click.echo("\nCluster Representatives:")
        for cluster_id, response in result.cluster_representatives.items():
            click.echo(f"  [{cluster_id}] {response[:80]}...")

    # Save to file if requested
    if output:
        output_path = Path(output)
        output_path.write_text(result.to_json())
        click.echo(f"\nResult saved to: {output}")


@main.command()
@click.option("--prompts-file", "-f", required=True, type=click.Path(exists=True), help="JSON/JSONL file with prompts")
@click.option("--provider", default="openai", help="LLM provider")
@click.option("--model", default="gpt-4o", help="Model name")
@click.option("--samples", "-n", default=50, help="Number of responses per prompt")
@click.option("--temperature", "-t", default=0.8, help="Sampling temperature")
@click.option("--output", "-o", required=True, type=click.Path(), help="Output JSON file")
def batch(
    prompts_file: str,
    provider: str,
    model: str,
    samples: int,
    temperature: float,
    output: str
):
    """Measure DF for multiple prompts from a file."""
    # Load prompts
    prompts_path = Path(prompts_file)
    if prompts_path.suffix == ".jsonl":
        with prompts_path.open() as f:
            data = [json.loads(line) for line in f]
            prompts = [item["prompt"] for item in data]
    elif prompts_path.suffix == ".json":
        with prompts_path.open() as f:
            data = json.load(f)
            prompts = data if isinstance(data, list) else data.get("prompts", [])
    else:
        click.echo("Error: File must be .json or .jsonl", err=True)
        return

    click.echo(f"Loaded {len(prompts)} prompts from {prompts_file}")

    # Measure DF for each
    measurer = DFMeasurer(provider=provider, model=model)
    results = []

    with click.progressbar(prompts, label="Measuring DF") as bar:
        for prompt in bar:
            result = measurer.measure(prompt, n_samples=samples, temperature=temperature)
            results.append(result.to_dict())

    # Save results
    output_path = Path(output)
    output_path.write_text(json.dumps(results, indent=2))
    click.echo(f"\nResults saved to: {output}")


@main.command()
@click.option("--baseline-df", "-b", required=True, type=float, help="Baseline DF (from formation)")
@click.option("--prompt", "-p", required=True, help="Test prompt")
@click.option("--provider", default="openai", help="LLM provider")
@click.option("--model", default="gpt-4o", help="Model name")
@click.option("--samples", "-n", default=50, help="Number of responses")
def compare(
    baseline_df: float,
    prompt: str,
    provider: str,
    model: str,
    samples: int
):
    """Compare measured DF to baseline (fidelity ratio)."""
    measurer = DFMeasurer(provider=provider, model=model)
    comparison = measurer.compare_df(prompt, baseline_df, n_samples=samples)

    result = comparison["result"]
    ratio = comparison["fidelity_ratio"]
    interpretation = comparison["interpretation"]

    click.echo("=" * 60)
    click.echo(f"Baseline DF: {baseline_df:.3f} bits")
    click.echo(f"Measured DF: {result.df_score:.3f} bits")
    click.echo(f"Fidelity Ratio: {ratio:.3f}")
    click.echo(f"Interpretation: {interpretation}")
    click.echo("=" * 60)

    # Color-coded result
    if 0.85 <= ratio <= 1.15:
        click.secho("✓ DF PRESERVED (formation success)", fg="green", bold=True)
    elif ratio < 0.7:
        click.secho("✗ DF COMPRESSED (over-constraint)", fg="red", bold=True)
    elif ratio > 1.3:
        click.secho("✗ DF EXPANDED (instability)", fg="yellow", bold=True)
    else:
        click.secho("~ MODERATE DEVIATION", fg="yellow")


if __name__ == "__main__":
    main()
