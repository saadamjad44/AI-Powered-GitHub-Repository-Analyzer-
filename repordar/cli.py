import sys
from pathlib import Path
from datetime import datetime

import typer
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn
from rich.syntax import Syntax
from rich import box
from rich.markdown import Markdown

from repordar import __version__, __app_name__, __description__
from repordar.utils.config import get, set_env, has_env
from repordar.utils.github_client import get_repo, check_rate_limit
from repordar.utils.rate_limiter import check_free_limit, increment_usage, get_daily_usage
from repordar.utils.license import (
    generate_license_key, register_license, validate_license,
    is_licensed, deactivate_license, list_licenses,
)
from repordar.utils.ai_summary import generate_summary
from repordar.utils.pdf_export import generate_pdf_report
from repordar.analyzer import analyze_repository


console = Console()
app = typer.Typer(
    name=__app_name__,
    help=__description__,
    add_completion=False,
)


def _overall_score(analysis: dict) -> int:
    cq = analysis.get("code_quality", {}).get("score", 0)
    sec = analysis.get("security", {}).get("score", 100)
    rd = analysis.get("readme", {}).get("score", 0)
    return round(cq * 0.35 + sec * 0.30 + rd * 0.35)


def _print_banner():
    banner = r"""
+================================================+
|              ____              ____             |
|             |  _ \ ___  _ __ |  _ \            |
|             | |_) / _ \| '_ \| |_) |           |
|             |  _ < (_) | |_) |  __/            |
|             |_| \_\___/| .__/|_|               |
|                        |_|                     |
|         ____   ____    ____    ____            |
|        |  _ \ / ___|  |  _ \  / ___|           |
|        | |_) | |      | |_) | \___ \           |
|        |  _ <| |___   |  _ <   ___) |          |
|        |_| \_|\____|  |_| \_\ |____/           |
|                                                 |
|     AI-Powered GitHub Repository Analyzer       |
|              v{version: <8}                        |
+================================================+
""".format(version=__version__)
    console.print(banner, style="bold cyan")


def _score_color(score: int) -> str:
    if score >= 80:
        return "green"
    elif score >= 60:
        return "yellow"
    else:
        return "red"


def _print_results(analysis: dict, repo_name: str, summary: str = ""):
    console.print(f"\n[bold cyan]=== {__app_name__} Analysis Report ===[/]")
    console.print(f"[bold]Repository:[/] {repo_name}\n")

    overall = _overall_score(analysis)
    score_style = _score_color(overall)

    console.print(Panel(
        f"[bold {score_style}]{overall}/100[/]",
        title="[bold]Overall Score",
        border_style=score_style,
    ))

    # Code Quality
    cq = analysis.get("code_quality", {})
    cq_score = cq.get("score", 0)
    cq_color = _score_color(cq_score)
    cq_table = Table(box=box.ROUNDED, border_style=cq_color)
    cq_table.add_column("Metric", style="bold")
    cq_table.add_column("Value")
    cq_table.add_row("Score", f"[{cq_color}]{cq_score}/100[/]")
    cq_table.add_row("Total Files", str(cq.get("total_files", "N/A")))
    cq_table.add_row("Lines of Code", f"{cq.get('total_lines', 0):,}")
    cq_table.add_row("Languages", str(cq.get("languages_detected", "N/A")))
    lang_breakdown = cq.get("language_breakdown", {})
    if lang_breakdown:
        top_langs = ", ".join(list(lang_breakdown.keys())[:5])
        cq_table.add_row("Top Languages", top_langs)
    console.print(Panel(cq_table, title="[bold]Code Quality", border_style=cq_color))

    # Security
    sec = analysis.get("security", {})
    sec_score = sec.get("score", 100)
    sec_color = _score_color(sec_score)
    issues = sec.get("issues", [])
    sec_table = Table(box=box.ROUNDED, border_style=sec_color)
    sec_table.add_column("Metric", style="bold")
    sec_table.add_column("Value")
    sec_table.add_row("Score", f"[{sec_color}]{sec_score}/100[/]")
    sec_table.add_row("Files Scanned", str(sec.get("scanned_files", 0)))
    sec_table.add_row("Critical", f"[red]{sec.get('critical', 0)}[/]")
    sec_table.add_row("High", f"[yellow]{sec.get('high', 0)}[/]")
    sec_table.add_row("Medium", str(sec.get("medium", 0)))
    console.print(Panel(sec_table, title="[bold]Security Analysis", border_style=sec_color))

    if issues:
        vuln_table = Table(box=box.SIMPLE, border_style="red")
        vuln_table.add_column("Severity", style="bold")
        vuln_table.add_column("Issue")
        vuln_table.add_column("File")
        for issue in issues[:8]:
            severity = issue.get("severity", "unknown")
            sev_style = {"critical": "red", "high": "yellow", "medium": "blue"}.get(severity, "white")
            vuln_table.add_row(
                f"[{sev_style}]{severity.title()}[/]",
                issue.get("message", "N/A")[:50],
                issue.get("file", "N/A")[:40],
            )
        console.print(vuln_table)
        if len(issues) > 8:
            console.print(f"[dim]... and {len(issues) - 8} more issues[/]")

    # README
    rd = analysis.get("readme", {})
    rd_score = rd.get("score", 0)
    rd_color = _score_color(rd_score)
    rd_table = Table(box=box.ROUNDED, border_style=rd_color)
    rd_table.add_column("Metric", style="bold")
    rd_table.add_column("Status")
    rd_table.add_row("Score", f"[{rd_color}]{rd_score}/100[/]")
    rd_table.add_row("Has README", "[green]Yes[/]" if rd.get("has_readme") else "[red]No[/]")
    rd_table.add_row("Installation Section", "[green]Yes[/]" if rd.get("has_installation") else "[red]No[/]")
    rd_table.add_row("Usage Section", "[green]Yes[/]" if rd.get("has_usage") else "[red]No[/]")
    rd_table.add_row("API Docs", "[green]Yes[/]" if rd.get("has_api_docs") else "[red]No[/]")
    rd_table.add_row("Contributing Guide", "[green]Yes[/]" if rd.get("has_contributing") else "[red]No[/]")
    rd_table.add_row("License Section", "[green]Yes[/]" if rd.get("has_license") else "[red]No[/]")
    rd_table.add_row("Badges", "[green]Yes[/]" if rd.get("has_badges") else "[red]No[/]")
    console.print(Panel(rd_table, title="[bold]README Quality", border_style=rd_color))

    # Tech Stack
    ts = analysis.get("tech_stack", {})
    ts_panel = Table(box=box.ROUNDED, border_style="blue")
    ts_panel.add_column("Category", style="bold")
    ts_panel.add_column("Value")
    ts_panel.add_row("Primary Language", ts.get("primary_language", "N/A"))
    langs = ts.get("languages", [])
    ts_panel.add_row("Languages", ", ".join(langs[:8]) if langs else "N/A")
    fws = ts.get("frameworks", [])
    if fws:
        ts_panel.add_row("Frameworks", ", ".join(fws[:8]))
    topics = ts.get("topics", [])
    if topics:
        ts_panel.add_row("Topics", ", ".join(topics[:10]))
    console.print(Panel(ts_panel, title="[bold]Tech Stack", border_style="blue"))

    # Contributors
    contribs = analysis.get("contributors", {})
    contrib_list = contribs.get("contributors", [])
    contrib_table = Table(box=box.ROUNDED, border_style="green")
    contrib_table.add_column("#", style="dim")
    contrib_table.add_column("Login", style="bold")
    contrib_table.add_column("Contributions")
    contrib_table.add_column("Role")
    for i, c in enumerate(contrib_list[:10], 1):
        contrib_table.add_row(
            str(i),
            c.get("login", "N/A"),
            str(c.get("contributions", 0)),
            c.get("role", "N/A"),
        )
    console.print(Panel(
        contrib_table,
        title=f"[bold]Contributors (top {min(len(contrib_list), 10)} of {contribs.get('total_count', 0)})[/]",
        border_style="green",
    ))

    # Summary
    if summary:
        console.print(Panel(Markdown(summary), title="[bold]AI Summary", border_style="magenta"))


@app.callback()
def callback():
    _print_banner()


@app.command()
def analyze(
    repo: str = typer.Argument(..., help="Repository in format owner/repo"),
    pdf: str = typer.Option(None, "--pdf", help="Export PDF report to file path"),
    no_ai: bool = typer.Option(False, "--no-ai", help="Skip AI-powered summary"),
):
    """Analyze a GitHub repository."""
    licensed = is_licensed()

    if not licensed:
        if not check_free_limit():
            daily = get_daily_usage()
            console.print(f"[red]X[/] Free tier limit reached ({daily}/3).")
            console.print("[yellow]Upgrade to Pro for unlimited analysis:[/]")
            console.print("  repordar license-generate")
            console.print("  repordar license-activate <KEY>")
            raise typer.Exit(1)

    if not has_env("GITHUB_TOKEN"):
        console.print("[yellow]! No GITHUB_TOKEN set. API rate limits will be low (60/hr).[/]")
        console.print("[yellow]  Set one: repordar config GITHUB_TOKEN <token>[/]")

    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        transient=False,
    ) as progress:
        task = progress.add_task("[cyan]Fetching repository...", total=5)

        try:
            gh_repo = get_repo(repo)
            progress.update(task, advance=1, description="[cyan]Analyzing code quality...")

            analysis = analyze_repository(gh_repo)
            progress.update(task, advance=1, description="[cyan]Checking security...")

            analysis["repo_name"] = repo
            analysis["description"] = gh_repo.description or ""
            progress.update(task, advance=1, description="[cyan]Calculating scores...")

            analysis["overall_score"] = _overall_score(analysis)

            summary = ""
            if not no_ai:
                progress.update(task, advance=1, description="[cyan]Generating AI summary...")
                summary = generate_summary(analysis)
            else:
                progress.update(task, advance=1)

            progress.update(task, advance=1, description="[green]Done!")

        except Exception as e:
            console.print(f"[red]X Error analyzing repository: {e}[/]")
            raise typer.Exit(1)

    if not licensed:
        increment_usage()

    _print_results(analysis, repo, summary)

    # PDF export
    if pdf:
        if not licensed:
            console.print("[red]X PDF export requires a Pro license.[/]")
            console.print("[yellow]Purchase a license and activate it with: repordar license-activate <KEY>[/]")
        else:
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
            ) as pdf_progress:
                pdf_progress.add_task("[cyan]Generating PDF report...", total=None)
                pdf_path = generate_pdf_report(analysis, pdf)
            console.print(f"[green]v[/] PDF report saved to: [bold]{pdf_path}[/]")


@app.command()
def config(
    key: str = typer.Argument(..., help="Config key (GITHUB_TOKEN, OPENAI_API_KEY, REPORADAR_LICENSE_KEY)"),
    value: str = typer.Argument(..., help="Config value"),
):
    """Set configuration values."""
    valid_keys = ["GITHUB_TOKEN", "OPENAI_API_KEY", "REPORADAR_LICENSE_KEY"]
    if key not in valid_keys:
        console.print(f"[red]Invalid key. Valid keys: {', '.join(valid_keys)}[/]")
        raise typer.Exit(1)

    set_env(key, value)
    console.print(f"[green]v[/] [bold]{key}[/] saved to ~/.repordar/.env")


@app.command()
def config_show():
    """Show current configuration."""
    keys = ["GITHUB_TOKEN", "OPENAI_API_KEY", "REPORADAR_LICENSE_KEY"]
    table = Table(box=box.ROUNDED)
    table.add_column("Key", style="bold")
    table.add_column("Status")
    for key in keys:
        val = get(key, "")
        status = "[green]Set[/]" if val else "[red]Not set[/]"
        table.add_row(key, status)

    rate = check_rate_limit()
    table.add_row("API Rate Remaining", str(rate.get("remaining", "?")))

    table.add_row("License", "[green]Pro[/]" if is_licensed() else "[yellow]Free[/]")
    usage = get_daily_usage()
    table.add_row("Daily Usage", f"{usage}/3" if not is_licensed() else "Unlimited (Pro)")
    console.print(table)


@app.command()
def license_generate(
    count: int = typer.Option(1, "--count", "-c", help="Number of license keys to generate"),
):
    """Generate new license keys (admin use)."""
    console.print("[bold]Generated License Keys:[/]\n")
    for _ in range(count):
        key = generate_license_key()
        register_license(key)
        console.print(Panel(key, border_style="green"))


@app.command()
def license_activate(
    key: str = typer.Argument(..., help="License key to activate"),
):
    """Activate a license key on this machine."""
    if validate_license(key):
        set_env("REPORADAR_LICENSE_KEY", key)
        console.print("[green]v License activated successfully![/]")
        console.print("You now have access to all Pro features.")
    else:
        console.print("[red]X Invalid or expired license key.[/]")
        console.print("Contact support to purchase a valid license.")


@app.command()
def license_deactivate(
    key: str = typer.Argument(..., help="License key to deactivate"),
):
    """Deactivate a license key."""
    if deactivate_license(key):
        console.print("[green]v License deactivated.[/]")
    else:
        console.print("[red]X License key not found.[/]")


@app.command()
def license_list():
    """List all registered license keys."""
    licenses = list_licenses()
    if not licenses:
        console.print("[yellow]No licenses registered.[/]")
        return
    table = Table(box=box.ROUNDED)
    table.add_column("License Key", style="bold")
    table.add_column("Owner")
    table.add_column("Activated At")
    table.add_column("Status")
    for lic in licenses:
        status = "[green]Active[/]" if lic.get("active") else "[red]Inactive[/]"
        table.add_row(
            lic.get("key", "N/A")[:20] + "...",
            lic.get("owner", "N/A"),
            lic.get("activated_at", "N/A")[:10],
            status,
        )
    console.print(table)


@app.command()
def version():
    """Show version information."""
    console.print(f"[bold cyan]{__app_name__}[/] version [bold]{__version__}[/]")


def main():
    if len(sys.argv) == 1:
        sys.argv.append("--help")
    app()
