from repordar.utils.github_client import safe_request


def _classify_file(path: str) -> str:
    ext_map = {
        ".py": "python", ".js": "javascript", ".ts": "typescript",
        ".jsx": "javascript", ".tsx": "typescript", ".java": "java",
        ".go": "go", ".rs": "rust", ".rb": "ruby", ".php": "php",
        ".c": "c", ".cpp": "cpp", ".h": "c", ".hpp": "cpp",
        ".cs": "csharp", ".swift": "swift", ".kt": "kotlin",
        ".scala": "scala", ".vue": "vue", ".svelte": "svelte",
        ".html": "html", ".css": "css", ".scss": "scss",
        ".less": "less", ".sql": "sql", ".sh": "shell",
        ".yaml": "yaml", ".yml": "yaml", ".json": "json",
        ".xml": "xml", ".md": "markdown", ".r": "r",
        ".lua": "lua", ".ex": "elixir", ".exs": "elixir",
    }
    _, _, ext = path.rpartition(".")
    return ext_map.get(f".{ext}" if not ext.startswith(".") else ext, "other")


def _is_code_file(path: str) -> bool:
    skip_dirs = {
        "node_modules", "venv", ".venv", "__pycache__", ".git",
        "vendor", ".next", "dist", "build", ".tox", "target",
        "bin", "obj", "coverage", ".coverage",
    }
    parts = path.replace("\\", "/").split("/")
    for part in parts:
        if part in skip_dirs or part.startswith("."):
            return False
    code_exts = {
        ".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".go", ".rs",
        ".rb", ".php", ".c", ".cpp", ".h", ".hpp", ".cs", ".swift",
        ".kt", ".scala", ".vue", ".svelte", ".html", ".css", ".scss",
        ".less", ".sql", ".sh", ".yaml", ".yml", ".json", ".xml",
        ".lua", ".ex", ".exs", ".r", ".md", ".txt", ".cfg",
        ".conf", ".ini", ".toml", ".gradle", ".properties",
    }
    return any(path.endswith(ext) for ext in code_exts)


def _rate_complexity(lines_of_code: int, file_count: int) -> dict:
    score = 100
    details = []

    if file_count > 500:
        score -= 15
        details.append("Large project (>500 files) reduces maintainability score")
    elif file_count > 100:
        score -= 5

    if lines_of_code > 100000:
        score -= 15
        details.append("Very large codebase (>100K lines) impacts score")
    elif lines_of_code > 50000:
        score -= 8
        details.append("Large codebase (>50K lines)")

    score = max(score, 0)
    return {"score": score, "details": details}


def analyze_code_quality(repo) -> dict:
    try:
        total_files = 0
        total_lines = 0
        language_counts = {}
        file_extensions = {}

        contents = safe_request(repo.get_contents, "")
        if contents is None:
            return {"score": 0, "total_files": 0, "total_lines": 0,
                    "languages_detected": 0, "details": ["Could not access repository contents"]}

        stack = list(contents)
        while stack:
            item = stack.pop()
            try:
                if item.type == "dir":
                    sub_contents = safe_request(repo.get_contents, item.path)
                    if sub_contents:
                        stack.extend(sub_contents)
                elif item.type == "file" and _is_code_file(item.path):
                    total_files += 1
                    lang = _classify_file(item.path)
                    language_counts[lang] = language_counts.get(lang, 0) + 1
                    ext = item.path.rpartition(".")[-1]
                    file_extensions[ext] = file_extensions.get(ext, 0) + 1

                    if total_files <= 200:
                        try:
                            file_content = safe_request(repo.get_contents, item.path)
                            if file_content and file_content.type == "file":
                                content = file_content.decoded_content.decode("utf-8", errors="ignore")
                                total_lines += content.count("\n") + 1
                        except Exception:
                            pass
            except Exception:
                continue

        result = _rate_complexity(total_lines, total_files)

        return {
            "score": result["score"],
            "total_files": total_files,
            "total_lines": total_lines,
            "languages_detected": len(language_counts),
            "language_breakdown": dict(sorted(language_counts.items(), key=lambda x: -x[1])[:10]),
            "details": result["details"],
        }
    except Exception as e:
        return {
            "score": 0,
            "total_files": 0,
            "total_lines": 0,
            "languages_detected": 0,
            "details": [f"Error analyzing code quality: {e}"],
        }
