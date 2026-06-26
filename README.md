# RepoRadar

**AI-Powered GitHub Repository Analyzer**

Analyze any GitHub repository and get instant insights on code quality, security vulnerabilities, README completeness, tech stack, and contributor activity — all from your terminal.

## Features

- **Code Quality Score** — Analyzes file count, lines of code, and language diversity
- **Security Vulnerability Scan** — Detects hardcoded secrets, API keys, tokens, and credentials
- **README Quality Check** — Scores documentation completeness (installation, usage, API docs, etc.)
- **Tech Stack Detection** — Identifies languages, frameworks, and dependencies
- **Contributor Activity Report** — Shows top contributors and contribution stats
- **AI Summary** — Get a natural language summary via OpenAI (bring your own API key)
- **PDF Report Export** — Export professional PDF reports (Pro feature)

## Installation

### Via pip

```bash
pip install repordar
```

### From source

```bash
git clone https://github.com/yourusername/repordar.git
cd repordar
pip install -e .
```

## Quick Start

```bash
# Set your GitHub token (required for higher API limits)
repordar config GITHUB_TOKEN your_github_token_here

# Analyze any public repository
repordar analyze owner/repo

# Example
repordar analyze pandas-dev/pandas
```

## Configuration

```bash
# Set GitHub token (get one from https://github.com/settings/tokens)
repordar config GITHUB_TOKEN ghp_xxxxxxxxxxxx

# Set OpenAI API key (for AI-powered summary)
repordar config OPENAI_API_KEY sk-xxxxxxxxxxxx

# View current configuration
repordar config-show
```

## Usage

### Analyze a repository

```bash
# Basic analysis (free tier: 3/day)
repordar analyze owner/repo

# Skip AI summary (faster)
repordar analyze owner/repo --no-ai

# Export PDF report (Pro feature)
repordar analyze owner/repo --pdf report.pdf
```

### License Management

```bash
# Generate a license key (admin)
repordar license-generate

# Activate a license
repordar license-activate YOUR-LICENSE-KEY

# List all licenses
repordar license-list

# Deactivate a license
repordar license-deactivate YOUR-LICENSE-KEY

# Check version
repordar version
```

## Free vs Pro

| Feature | Free | Pro |
|---------|------|-----|
| Public repo analysis | ✅ (3/day) | ✅ (Unlimited) |
| Private repo analysis | ❌ | ✅ |
| Code quality score | ✅ | ✅ |
| Security scan | ✅ | ✅ |
| README check | ✅ | ✅ |
| Tech stack detection | ✅ | ✅ |
| Contributor report | ✅ | ✅ |
| AI summary | ✅ | ✅ |
| PDF export | ❌ | ✅ |
| Rate limit handling | ✅ | ✅ |

## Pro License

Purchase a Pro license to unlock unlimited analysis and PDF export.

1. Buy a license at [repordar.dev](https://repordar.dev)
2. Activate it: `repordar license-activate YOUR-KEY`
3. Enjoy unlimited usage!

## Building Executable (Windows)

```bash
# Install PyInstaller
pip install pyinstaller

# Build single-file executable
pyinstaller --onefile --name repordar repordar/__main__.py

# The .exe will be in the dist/ directory
```

## Project Structure

```
repordar/
├── repordar/
│   ├── __init__.py          # Package metadata
│   ├── __main__.py          # Entry point
│   ├── cli.py               # CLI commands (Typer + Rich)
│   ├── analyzer/
│   │   ├── code_quality.py  # Code quality analysis
│   │   ├── security.py      # Security vulnerability scan
│   │   ├── readme_check.py  # README quality scoring
│   │   ├── tech_stack.py    # Tech stack detection
│   │   └── contributors.py  # Contributor analysis
│   └── utils/
│       ├── github_client.py # GitHub API wrapper
│       ├── config.py        # Config (.env) management
│       ├── rate_limiter.py  # Free tier rate limiter
│       ├── license.py       # License key system
│       ├── ai_summary.py    # OpenAI integration
│       └── pdf_export.py    # PDF report generation
├── requirements.txt
├── setup.py
└── README.md
```

## License

MIT License — see LICENSE file for details.
