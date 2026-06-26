from repordar.analyzer.code_quality import analyze_code_quality
from repordar.analyzer.security import analyze_security
from repordar.analyzer.readme_check import analyze_readme
from repordar.analyzer.tech_stack import analyze_tech_stack
from repordar.analyzer.contributors import analyze_contributors


def analyze_repository(repo) -> dict:
    return {
        "code_quality": analyze_code_quality(repo),
        "security": analyze_security(repo),
        "readme": analyze_readme(repo),
        "tech_stack": analyze_tech_stack(repo),
        "contributors": analyze_contributors(repo),
    }
