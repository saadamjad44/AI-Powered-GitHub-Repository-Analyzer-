import json
from repordar.utils.config import get


def generate_summary(analysis: dict) -> str:
    api_key = get("OPENAI_API_KEY")
    if not api_key:
        return _local_summary(analysis)

    try:
        import openai
        client = openai.OpenAI(api_key=api_key)
        prompt = _build_prompt(analysis)
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": "You are a code review expert. Summarize repository analysis results concisely."},
                {"role": "user", "content": prompt},
            ],
            max_tokens=500,
            temperature=0.3,
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        return _local_summary(analysis)


def _build_prompt(analysis: dict) -> str:
    return f"""Analyze this GitHub repository and provide a concise executive summary:

Repository: {analysis.get('repo_name', 'N/A')}
Overall Score: {analysis.get('overall_score', 'N/A')}/100

Code Quality Score: {analysis.get('code_quality', {}).get('score', 'N/A')}/100
- Total Files: {analysis.get('code_quality', {}).get('total_files', 'N/A')}
- Lines of Code: {analysis.get('code_quality', {}).get('total_lines', 'N/A')}

Security Issues: {len(analysis.get('security', {}).get('issues', []))}
- Critical: {sum(1 for i in analysis.get('security', {}).get('issues', []) if i.get('severity') == 'critical')}
- High: {sum(1 for i in analysis.get('security', {}).get('issues', []) if i.get('severity') == 'high')}
- Medium: {sum(1 for i in analysis.get('security', {}).get('issues', []) if i.get('severity') == 'medium')}

README Quality: {analysis.get('readme', {}).get('score', 'N/A')}/100

Tech Stack: {', '.join(analysis.get('tech_stack', {}).get('languages', []))}

Contributors: {len(analysis.get('contributors', {}).get('contributors', []))}

Provide: 
1. Overall assessment (good/needs improvement/poor)
2. Key strengths
3. Critical issues to address
4. Recommendations"""


def _local_summary(analysis: dict) -> str:
    lines = []
    lines.append(f"Repository: {analysis.get('repo_name', 'N/A')}")
    lines.append(f"Overall Score: {analysis.get('overall_score', 'N/A')}/100")
    lines.append("")
    lines.append(f"Code Quality: {analysis.get('code_quality', {}).get('score', 'N/A')}/100")
    lines.append(f"  Files: {analysis.get('code_quality', {}).get('total_files', 'N/A')}")
    lines.append(f"  Lines of Code: {analysis.get('code_quality', {}).get('total_lines', 'N/A')}")
    lines.append("")
    sec = analysis.get('security', {})
    issues = sec.get('issues', [])
    lines.append(f"Security: {len(issues)} issues found")
    if issues:
        for s in ['critical', 'high', 'medium']:
            count = sum(1 for i in issues if i.get('severity') == s)
            if count:
                lines.append(f"  {s.title()}: {count}")
    lines.append("")
    lines.append(f"README Quality: {analysis.get('readme', {}).get('score', 'N/A')}/100")
    lines.append("")
    ts = analysis.get('tech_stack', {})
    lines.append(f"Languages: {', '.join(ts.get('languages', []))}")
    lines.append(f"Frameworks: {', '.join(ts.get('frameworks', []))}")
    lines.append("")
    contribs = analysis.get('contributors', {}).get('contributors', [])
    lines.append(f"Contributors: {len(contribs)}")
    return "\n".join(lines)
