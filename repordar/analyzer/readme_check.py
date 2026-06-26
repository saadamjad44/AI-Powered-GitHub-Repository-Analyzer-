import re


_SECTIONS = {
    "installation": re.compile(r"(?i)(##\s*installation|##\s*getting\s*started|##\s*setup|##\s*quick\s*start)"),
    "usage": re.compile(r"(?i)(##\s*usage|##\s*examples?|##\s*how\s*to\s*use)"),
    "api_docs": re.compile(r"(?i)(##\s*api|##\s*reference|##\s*documentation|##\s*endpoints?)"),
    "contributing": re.compile(r"(?i)(##\s*contributing|##\s*contributors?|##\s*how\s*to\s*contribute|##\s*development)"),
    "license": re.compile(r"(?i)(##\s*license|##\s*licensing)"),
    "tests": re.compile(r"(?i)(##\s*tests?|##\s*testing|##\s*test)"),
    "changelog": re.compile(r"(?i)(##\s*changelog|##\s*change\s*log|##\s*release\s*notes?)"),
}


def analyze_readme(repo) -> dict:
    result = {
        "score": 0,
        "has_readme": False,
        "length": 0,
        "has_installation": False,
        "has_usage": False,
        "has_api_docs": False,
        "has_contributing": False,
        "has_license": False,
        "has_tests": False,
        "has_changelog": False,
        "has_badges": False,
        "has_toc": False,
        "details": [],
    }

    try:
        contents = repo.get_contents("README.md")
        readme_content = contents.decoded_content.decode("utf-8", errors="ignore")
        result["has_readme"] = True
        result["length"] = len(readme_content)

        for key, pattern in _SECTIONS.items():
            result[f"has_{key}"] = bool(pattern.search(readme_content))

        result["has_badges"] = bool(re.search(r"!\[.*\]\(https?://img\.shields\.io", readme_content))
        toc_pattern = re.compile(r"(?i)(##\s*table\s*of\s*contents|-\s*\[.*\]\(#)", re.MULTILINE)
        result["has_toc"] = bool(toc_pattern.search(readme_content))

        url_count = len(re.findall(r"https?://", readme_content))
        has_code_examples = bool(re.search(r"```", readme_content))

        score = 0
        if result["length"] > 500:
            score += 15
        if result["length"] > 2000:
            score += 10

        if result["has_installation"]:
            score += 15
        if result["has_usage"]:
            score += 15
        if result["has_api_docs"]:
            score += 12
        if result["has_contributing"]:
            score += 10
        if result["has_license"]:
            score += 10
        if result["has_tests"]:
            score += 5
        if result["has_badges"]:
            score += 8
        if result["has_toc"]:
            score += 5
        if has_code_examples:
            score += 8
        if url_count >= 3:
            score += 2

        result["score"] = min(score, 100)

    except Exception:
        result["details"].append("No README.md found in repository root")

    return result
