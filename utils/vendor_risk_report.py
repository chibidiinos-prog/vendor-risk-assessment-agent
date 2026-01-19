# file: vendor_risk_report.py

from reportlab.lib.pagesizes import LETTER
from reportlab.pdfgen import canvas
from reportlab.lib.units import inch
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
from reportlab.lib.enums import TA_LEFT, TA_CENTER
from reportlab.lib import colors


def generate_vendor_risk_report(extracted_facts: dict,
                             vendor_risk_score: dict,
                             output_path: str) -> None:
    """
    Generate a Vendor Risk Assessment PDF from extracted facts and risk score.

    :param extracted_facts: dict with keys like:
        - vendor_name
        - handles_sensitive_data
        - sensitive_data_types (list[str])
        - certifications (list[str])
        - security_controls (list[dict])
        - notes (str)
    :param vendor_risk_score: dict with keys like:
        - vendor_name
        - domain_score
        - risk_level
        - impact_score
        - certification_requirements (dict)
    :param output_path: where to save the generated PDF
    """

    doc = SimpleDocTemplate(
        output_path,
        pagesize=LETTER,
        rightMargin=0.75 * inch,
        leftMargin=0.75 * inch,
        topMargin=0.75 * inch,
        bottomMargin=0.75 * inch,
    )

    styles = getSampleStyleSheet()
    # Custom styles
    title_style = ParagraphStyle(
        name="Title",
        parent=styles["Heading1"],
        alignment=TA_CENTER,
        fontSize=18,
        spaceAfter=18,
    )
    section_header = ParagraphStyle(
        name="SectionHeader",
        parent=styles["Heading2"],
        fontSize=14,
        textColor=colors.darkblue,
        spaceBefore=12,
        spaceAfter=6,
    )
    subsection_header = ParagraphStyle(
        name="SubsectionHeader",
        parent=styles["Heading3"],
        fontSize=12,
        textColor=colors.darkgreen,
        spaceBefore=8,
        spaceAfter=4,
    )
    body = ParagraphStyle(
        name="Body",
        parent=styles["Normal"],
        alignment=TA_LEFT,
        fontSize=10,
        leading=13,
        spaceAfter=3,
    )

    elements = []

    # ----------------------
    # Title page / header
    # ----------------------
    vendor_name = extracted_facts.get("vendor_name", "Unknown Vendor")
    elements.append(Paragraph("Vendor Risk Assessment Report", title_style))
    elements.append(Spacer(1, 0.3 * inch))
    elements.append(Paragraph(f"<b>Vendor:</b> {vendor_name}", body))
    elements.append(Spacer(1, 0.15 * inch))

    # ----------------------
    # Vendor overview
    # ----------------------
    elements.append(Spacer(1, 0.1 * inch))
    elements.append(Paragraph("Vendor overview", section_header))

    handles_sensitive = extracted_facts.get("handles_sensitive_data", False)
    sensitive_types = extracted_facts.get("sensitive_data_types", [])
    certifications = extracted_facts.get("certifications", [])
    notes = extracted_facts.get("notes", "")

    elements.append(Paragraph(
        f"<b>Handles sensitive data:</b> {'Yes' if handles_sensitive else 'No'}",
        body,
    ))

    if sensitive_types:
        safe_types = ", ".join(map(str, sensitive_types))
        elements.append(Paragraph(f"<b>Sensitive data types:</b> {safe_types}", body))

    if certifications:
        cert_str = ", ".join(map(str, certifications))
        elements.append(Paragraph(f"<b>Certifications:</b> {cert_str}", body))

    if notes:
        elements.append(Paragraph(f"<b>Notes:</b> {notes}", body))

    # ----------------------
    # Risk assessment summary
    # ----------------------
    elements.append(Spacer(1, 0.2 * inch))
    elements.append(Paragraph("Risk assessment summary", section_header))

    domain_score = vendor_risk_score.get("domain_score", "N/A")
    risk_level = vendor_risk_score.get("risk_level", "N/A")
    impact_score = vendor_risk_score.get("impact_score", "N/A")
    cert_reqs = vendor_risk_score.get("certification_requirements", {})

    iso_required = cert_reqs.get("iso27001_required", False)

    elements.append(Paragraph(f"<b>Domain score:</b> {domain_score}", body))
    elements.append(Paragraph(f"<b>Risk level:</b> {risk_level}", body))
    elements.append(Paragraph(f"<b>Impact score:</b> {impact_score}", body))
    elements.append(
        Paragraph(
            f"<b>ISO 27001 required:</b> {'Yes' if iso_required else 'No'}",
            body,
        )
    )

    # ----------------------
    # Security controls (grouped by section)
    # ----------------------
    elements.append(PageBreak())
    elements.append(Paragraph("Security controls", section_header))

    controls = extracted_facts.get("security_controls", [])

    # Group by section
    grouped = {}
    for c in controls:
        section = c.get("section", "Other")
        grouped.setdefault(section, []).append(c)

    # Deterministic order for readability
    section_order = [
        "InfoSec",
        "SensitiveData",
        "BCP_DR",
        "ThirdParty",
        "Physical",
        "HR",
        "Audit",
    ]
    # Add any other sections not in the list
    other_sections = [s for s in grouped.keys() if s not in section_order]
    full_order = section_order + sorted(other_sections)

    for section_name in full_order:
        if section_name not in grouped:
            continue

        elements.append(Spacer(1, 0.15 * inch))
        elements.append(Paragraph(section_name, subsection_header))

        for c in sorted(grouped[section_name], key=lambda x: int(x.get("control_id", 0))):
            cid = c.get("control_id", "")
            desc = c.get("description", "")
            present = c.get("present", "")
            line = f"<b>Control {cid}</b> ({present}): {desc}"
            elements.append(Paragraph(line, body))

    # Build PDF
    doc.build(elements)
