import tempfile
from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, HRFlowable,
)


def generate_pdf_report(analysis: dict, output_path: str | Path | None = None) -> str:
    if output_path is None:
        safe_name = analysis.get("repo_name", "repository").replace("/", "_")
        output_path = Path(tempfile.gettempdir()) / f"repordar_{safe_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    else:
        output_path = Path(output_path)

    doc = SimpleDocTemplate(
        str(output_path),
        pagesize=letter,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        rightMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "CustomTitle", parent=styles["Title"],
        fontSize=26, spaceAfter=6, textColor=colors.HexColor("#1a1a2e"),
    )
    heading_style = ParagraphStyle(
        "CustomHeading", parent=styles["Heading2"],
        fontSize=16, spaceAfter=8, spaceBefore=16,
        textColor=colors.HexColor("#16213e"),
    )
    normal_style = ParagraphStyle(
        "CustomNormal", parent=styles["Normal"],
        fontSize=11, leading=15, spaceAfter=6,
    )
    score_style = ParagraphStyle(
        "ScoreStyle", parent=styles["Normal"],
        fontSize=14, leading=18, spaceAfter=4,
        textColor=colors.HexColor("#0f3460"),
    )

    elements = []

    elements.append(Paragraph("RepoRadar Report", title_style))
    elements.append(Paragraph(f"Repository: {analysis.get('repo_name', 'N/A')}", heading_style))
    elements.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#16213e")))
    elements.append(Spacer(1, 12))

    overall = analysis.get("overall_score", 0)
    elements.append(Paragraph(f"Overall Score: {overall}/100", score_style))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", normal_style))
    elements.append(Paragraph(f"Description: {analysis.get('description', 'N/A')}", normal_style))
    elements.append(Spacer(1, 16))

    # Code Quality
    elements.append(Paragraph("Code Quality", heading_style))
    cq = analysis.get("code_quality", {})
    cq_data = [
        ["Metric", "Value"],
        ["Score", f"{cq.get('score', 'N/A')}/100"],
        ["Total Files", str(cq.get("total_files", "N/A"))],
        ["Lines of Code", str(cq.get("total_lines", "N/A"))],
        ["Languages Detected", str(cq.get("languages_detected", "N/A"))],
    ]
    cq_table = Table(cq_data, colWidths=[2.5 * inch, 3 * inch])
    cq_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 11),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f5f5")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    elements.append(cq_table)
    elements.append(Spacer(1, 16))

    # Security
    elements.append(Paragraph("Security Analysis", heading_style))
    sec = analysis.get("security", {})
    issues = sec.get("issues", [])
    elements.append(Paragraph(f"Total Issues: {len(issues)}", normal_style))
    if issues:
        vuln_data = [["Severity", "Issue", "File"]]
        for issue in issues[:20]:
            vuln_data.append([
                issue.get("severity", "unknown").title(),
                issue.get("message", "N/A"),
                issue.get("file", "N/A"),
            ])
        vuln_table = Table(vuln_data, colWidths=[1 * inch, 2.5 * inch, 2.5 * inch])
        vuln_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e94560")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#fff5f5")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(vuln_table)
    elements.append(Spacer(1, 16))

    # README
    elements.append(Paragraph("README Quality", heading_style))
    rd = analysis.get("readme", {})
    rd_data = [
        ["Metric", "Value"],
        ["Score", f"{rd.get('score', 'N/A')}/100"],
        ["Has Installation", "Yes" if rd.get("has_installation") else "No"],
        ["Has Usage", "Yes" if rd.get("has_usage") else "No"],
        ["Has API Docs", "Yes" if rd.get("has_api_docs") else "No"],
        ["Has Contributing", "Yes" if rd.get("has_contributing") else "No"],
        ["Has License", "Yes" if rd.get("has_license") else "No"],
        ["Length (chars)", str(rd.get("length", "N/A"))],
    ]
    rd_table = Table(rd_data, colWidths=[2.5 * inch, 3 * inch])
    rd_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f5f5f5")),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    elements.append(rd_table)
    elements.append(Spacer(1, 16))

    # Tech Stack
    elements.append(Paragraph("Tech Stack", heading_style))
    ts = analysis.get("tech_stack", {})
    lang_list = ts.get("languages", [])
    fw_list = ts.get("frameworks", [])
    dep_list = ts.get("dependencies", [])
    elements.append(Paragraph(f"Languages: {', '.join(lang_list) if lang_list else 'N/A'}", normal_style))
    elements.append(Paragraph(f"Frameworks: {', '.join(fw_list) if fw_list else 'N/A'}", normal_style))
    if dep_list:
        elements.append(Paragraph(f"Top Dependencies: {', '.join(dep_list[:15])}", normal_style))
    elements.append(Spacer(1, 16))

    # Contributors
    elements.append(Paragraph("Contributor Activity", heading_style))
    contribs = analysis.get("contributors", {}).get("contributors", [])
    elements.append(Paragraph(f"Total Contributors: {len(contribs)}", normal_style))
    if contribs:
        contrib_data = [["#", "Login", "Contributions", "Role"]]
        for i, c in enumerate(contribs[:15], 1):
            contrib_data.append([
                str(i),
                c.get("login", "N/A"),
                str(c.get("contributions", 0)),
                c.get("role", "N/A"),
            ])
        c_table = Table(contrib_data, colWidths=[0.4 * inch, 1.8 * inch, 1.2 * inch, 2 * inch])
        c_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#16213e")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, 0), 9),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f0f0f0")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 4),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ]))
        elements.append(c_table)

    # Summary section
    summary = analysis.get("summary", "")
    if summary:
        elements.append(Spacer(1, 16))
        elements.append(Paragraph("AI Summary", heading_style))
        elements.append(Paragraph(summary.replace("\n", "<br/>"), normal_style))

    elements.append(Spacer(1, 20))
    elements.append(HRFlowable(width="100%", thickness=1, color=colors.grey))
    elements.append(Spacer(1, 6))
    elements.append(Paragraph("Generated by RepoRadar — AI-Powered GitHub Repository Analyzer", ParagraphStyle(
        "Footer", parent=styles["Normal"], fontSize=9, textColor=colors.grey, alignment=1,
    )))

    doc.build(elements)
    return str(output_path)
