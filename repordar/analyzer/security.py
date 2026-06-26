import re


_PATTERNS = [
    ("hardcoded_password", re.compile(r'(?:password|passwd|pwd)\s*[=:]\s*["\'][^"\']+["\']', re.I), "high"),
    ("api_key", re.compile(r'(?:api[_-]?key|apikey|api[_-]?secret)\s*[=:]\s*["\'][^"\']+["\']', re.I), "critical"),
    ("aws_access_key", re.compile(r'AKIA[0-9A-Z]{16}', re.I), "critical"),
    ("aws_secret_key", re.compile(r'(?<![a-zA-Z0-9])[a-zA-Z0-9\/+]{40}(?![a-zA-Z0-9\/+])'), "high"),
    ("private_key", re.compile(r'-----BEGIN\s?(RSA|DSA|EC|OPENSSH|PGP)?\s?PRIVATE KEY-----'), "critical"),
    ("token", re.compile(r'(?:token|secret|auth)\s*[=:]\s*["\'][^"\']+["\']', re.I), "high"),
    ("connection_string", re.compile(r'(?:connection\s*string|connstr)\s*[=:]\s*["\'][^"\']+["\']', re.I), "high"),
    ("npm_token", re.compile(r'npm_[A-Za-z0-9]{36}', re.I), "critical"),
    ("gh_token", re.compile(r'gh[pousr]_[A-Za-z0-9_]{36,}', re.I), "critical"),
    ("slack_token", re.compile(r'xox[baprs]-[0-9A-Za-z-]{10,}', re.I), "critical"),
    ("jwt_token", re.compile(r'eyJ[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+\.[a-zA-Z0-9_-]+'), "high"),
    ("generic_secret", re.compile(r'(?:secret|password|passwd)\s*=\s*["\'][^"\']+["\']', re.I), "high"),
]


_EXCLUDED_PATHS = {
    "node_modules", ".venv", "venv", "__pycache__", ".git",
    "vendor", ".next", "dist", "build", ".tox", "target",
    ".env.example", ".env.sample", "package-lock.json", "yarn.lock",
    "poetry.lock", "Gemfile.lock", "*.min.js", "*.map",
}


def _should_skip(path: str) -> bool:
    parts = path.replace("\\", "/").split("/")
    for part in parts:
        if part in _EXCLUDED_PATHS or part.startswith("."):
            return True
    return False


def analyze_security(repo) -> dict:
    issues = []
    scanned_files = 0

    try:
        from repordar.utils.github_client import safe_request
        contents = safe_request(repo.get_contents, "")
        if contents is None:
            return {"issues": [], "score": 100, "scanned_files": 0,
                    "error": "Could not access repository contents"}

        stack = list(contents)
        while stack and scanned_files < 300:
            item = stack.pop()
            try:
                if item.type == "dir":
                    if not _should_skip(item.path):
                        sub_contents = safe_request(repo.get_contents, item.path)
                        if sub_contents:
                            stack.extend(sub_contents)
                elif item.type == "file" and not _should_skip(item.path):
                    try:
                        file_content = safe_request(repo.get_contents, item.path)
                        if file_content and file_content.type == "file":
                            content = file_content.decoded_content.decode("utf-8", errors="ignore")
                            scanned_files += 1
                            for name, pattern, severity in _PATTERNS:
                                matches = pattern.findall(content)
                                for match in matches:
                                    if len(match) > 100:
                                        match = match[:100] + "..."
                                    issues.append({
                                        "type": name,
                                        "severity": severity,
                                        "file": item.path,
                                        "message": f"Possible {name.replace('_', ' ')} detected",
                                        "match": match[:80],
                                    })
                    except Exception:
                        continue
            except Exception:
                continue

        issues.sort(key=lambda x: {"critical": 0, "high": 1, "medium": 2}.get(x["severity"], 3))

        critical = sum(1 for i in issues if i["severity"] == "critical")
        high = sum(1 for i in issues if i["severity"] == "high")
        medium = sum(1 for i in issues if i["severity"] == "medium")

        # Score: start at 100, deduct for issues
        score = 100
        score -= critical * 20
        score -= high * 10
        score -= medium * 3
        score = max(score, 0)

        return {
            "issues": issues[:50],
            "score": score,
            "total_issues": len(issues),
            "critical": critical,
            "high": high,
            "medium": medium,
            "scanned_files": scanned_files,
            "error": None,
        }

    except Exception as e:
        return {
            "issues": [],
            "score": 0,
            "total_issues": 0,
            "critical": 0,
            "high": 0,
            "medium": 0,
            "scanned_files": 0,
            "error": str(e),
        }
