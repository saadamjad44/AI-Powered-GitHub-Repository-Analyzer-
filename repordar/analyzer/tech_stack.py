import re
from repordar.utils.github_client import safe_request


_FRAMEWORK_PATTERNS = {
    "Django": re.compile(r"(?i)django"),
    "Flask": re.compile(r"(?i)flask"),
    "FastAPI": re.compile(r"(?i)fastapi"),
    "React": re.compile(r"(?i)react"),
    "Vue.js": re.compile(r"(?i)vue"),
    "Angular": re.compile(r"(?i)angular"),
    "Next.js": re.compile(r"(?i)next[.\s]?js"),
    "Nuxt.js": re.compile(r"(?i)nuxt[.\s]?js"),
    "Express": re.compile(r"(?i)express"),
    "Spring": re.compile(r"(?i)spring\s*boot"),
    "Laravel": re.compile(r"(?i)laravel"),
    "Rails": re.compile(r"(?i)rails"),
    "ASP.NET": re.compile(r"(?i)asp\.net"),
    "Svelte": re.compile(r"(?i)svelte"),
    "Tailwind": re.compile(r"(?i)tailwind"),
    "Bootstrap": re.compile(r"(?i)bootstrap"),
    "PyTorch": re.compile(r"(?i)pytorch"),
    "TensorFlow": re.compile(r"(?i)tensorflow"),
    "jQuery": re.compile(r"(?i)jquery"),
    "Docker": re.compile(r"(?i)docker"),
}


def _get_dependency_files(repo) -> list[str]:
    dep_files = [
        "requirements.txt", "Pipfile", "pyproject.toml",
        "package.json", "yarn.lock", "package-lock.json",
        "Cargo.toml", "go.mod", "Gemfile", "build.gradle",
        "pom.xml", "composer.json", "Makefile", "CMakeLists.txt",
        "setup.py", "setup.cfg", "Cargo.lock", "go.sum",
        "Gemfile.lock", "Podfile", "Pubspec.yaml", "mix.exs",
    ]
    found = []
    for df in dep_files:
        try:
            item = safe_request(repo.get_contents, df)
            if item:
                found.append(df)
        except Exception:
            continue
    return found


def _detect_frameworks(repo) -> list[str]:
    frameworks = []
    try:
        contents = safe_request(repo.get_contents, "")
        if contents is None:
            return []

        stack = list(contents)
        scanned = 0
        while stack and scanned < 50:
            item = stack.pop()
            try:
                if item.type == "dir":
                    sub = safe_request(repo.get_contents, item.path)
                    if sub:
                        stack.extend(sub)
                elif item.type == "file":
                    scanned += 1
                    content = item.decoded_content.decode("utf-8", errors="ignore")
                    for fw_name, pattern in _FRAMEWORK_PATTERNS.items():
                        if pattern.search(content) and fw_name not in frameworks:
                            frameworks.append(fw_name)
            except Exception:
                continue
    except Exception:
        pass

    return frameworks


def analyze_tech_stack(repo) -> dict:
    try:
        languages_obj = safe_request(repo.get_languages)
        languages = list(languages_obj.keys()) if languages_obj else []

        dep_files = _get_dependency_files(repo)
        frameworks = _detect_frameworks(repo)

        topics = list(repo.get_topics()) if hasattr(repo, "get_topics") else []

        return {
            "languages": languages,
            "primary_language": repo.language or (languages[0] if languages else "Unknown"),
            "frameworks": list(set(frameworks)),
            "dependency_files": dep_files,
            "topics": topics,
        }

    except Exception as e:
        return {
            "languages": [],
            "primary_language": "Unknown",
            "frameworks": [],
            "dependency_files": [],
            "topics": [],
            "error": str(e),
        }
