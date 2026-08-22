"""
PDF Generation module using ReportLab for exporting patient summary reports.
"""

import io
import re
from typing import Dict, Any
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

def clean_markdown_for_pdf(text: str) -> str:
    """Clean markdown tags to make them compatible with ReportLab Paragraph HTML tags."""
    if not text:
        return ""
    # Convert bold **text** to <b>text</b>
    text = re.sub(r'\*\*(.*?)\*\*', r'<b>\1</b>', text)
    # Convert italic *text* to <i>text</i>
    text = re.sub(r'\*(.*?)\*', r'<i>\1</i>', text)
    # Remove header hashes
    text = re.sub(r'#{1,6}\s*', '', text)
    # Convert bullet points
    text = re.sub(r'^\s*[\-\*]\s+', '&bull; ', text, flags=re.MULTILINE)
    # Clean up double linebreaks
    text = text.replace("\n", "<br/>")
    return text


def create_patient_pdf_report(
    profile: Dict[str, Any],
    clinical_eval: Dict[str, Any],
    ml_eval: Dict[str, Any],
    assessment_text: str,
    diet_text: str
) -> bytes:
    """Generate a PDF report in-memory and return as bytes."""
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=11,
        leading=14,
        textColor=colors.HexColor('#2563EB'),
        spaceAfter=15
    )
    
    h2_style = ParagraphStyle(
        'SectionH2',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=13,
        textColor=colors.HexColor('#334155'),
        spaceAfter=6
    )
    
    disclaimer_style = ParagraphStyle(
        'DisclaimerText',
        parent=styles['Normal'],
        fontName='Helvetica-Oblique',
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#64748B'),
        spaceBefore=10
    )

    story = []
    
    # Header Banner
    story.append(Paragraph("DIABETIC NAVIGATOR PLATFORM", title_style))
    story.append(Paragraph("Clinical Risk Assessment & Personalized Care Summary", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2563EB'), spaceAfter=15))
    
    # Patient Demographics Table
    story.append(Paragraph("Patient Profile Summary", h2_style))
    
    demo_data = [
        [
            Paragraph("<b>Age:</b>", body_style), Paragraph(str(profile.get('age', 'N/A')), body_style),
            Paragraph("<b>Gender:</b>", body_style), Paragraph(str(profile.get('gender', 'N/A')), body_style)
        ],
        [
            Paragraph("<b>BMI:</b>", body_style), Paragraph(f"{profile.get('bmi', 'N/A')} ({profile.get('bmi_category', '')})", body_style),
            Paragraph("<b>Family History:</b>", body_style), Paragraph("Yes" if profile.get('family_history') else "No", body_style)
        ],
        [
            Paragraph("<b>Fasting Glucose:</b>", body_style), Paragraph(f"{profile.get('fasting_glucose', 0)} mg/dL", body_style),
            Paragraph("<b>HbA1c:</b>", body_style), Paragraph(f"{profile.get('hba1c', 0)} %", body_style)
        ]
    ]
    
    t_demo = Table(demo_data, colWidths=[110, 150, 110, 150])
    t_demo.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#F8FAFC')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#E2E8F0')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('TOPPADDING', (0,0), (-1,-1), 5),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t_demo)
    story.append(Spacer(1, 10))
    
    # Risk Results Banner Table
    story.append(Paragraph("Diabetic Risk Assessment Results", h2_style))
    
    risk_level = clinical_eval.get('risk_level', 'Low Risk')
    bg_color = colors.HexColor('#DC2626') if 'High' in risk_level else (colors.HexColor('#D97706') if 'Moderate' in risk_level else colors.HexColor('#16A34A'))
    
    risk_data = [
        [
            Paragraph("<font color='white'><b>RISK EVALUATION RESULT</b></font>", body_style),
            Paragraph(f"<font color='white'><b>{risk_level.upper()}</b></font>", body_style)
        ],
        [
            Paragraph("Clinical Guidelines Score:", body_style),
            Paragraph(f"<b>{clinical_eval.get('risk_score', 0)} / 100</b>", body_style)
        ],
        [
            Paragraph("ML Classifier Probability:", body_style),
            Paragraph(f"<b>{ml_eval.get('ml_probability', 0)} %</b>", body_style)
        ]
    ]
    
    t_risk = Table(risk_data, colWidths=[200, 320])
    t_risk.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), bg_color),
        ('BACKGROUND', (0,1), (-1,-1), colors.HexColor('#F1F5F9')),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor('#CBD5E1')),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.HexColor('#CBD5E1')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_risk)
    story.append(Spacer(1, 12))

    # Assessment & Recommendations Section
    story.append(Paragraph("Clinical Analysis & Medical Insights", h2_style))
    clean_assess = clean_markdown_for_pdf(assessment_text)
    story.append(Paragraph(clean_assess, body_style))
    story.append(Spacer(1, 10))
    
    # Diet Plan Summary Section
    story.append(Paragraph("Personalized Nutrition Protocol", h2_style))
    clean_diet = clean_markdown_for_pdf(diet_text)
    story.append(Paragraph(clean_diet, body_style))
    story.append(Spacer(1, 15))
    
    # Medical Disclaimer Footer
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor('#94A3B8'), spaceBefore=10, spaceAfter=8))
    disclaimer = (
        "<b>MEDICAL DISCLAIMER:</b> This summary report is generated automatically by the Diabetic Navigator Platform "
        "for educational and preliminary risk screening purposes only based on ADA guidelines and machine learning models. "
        "It DOES NOT constitute formal clinical diagnosis, medical treatment, or physician advice. Always consult a licensed healthcare professional."
    )
    story.append(Paragraph(disclaimer, disclaimer_style))
    
    doc.build(story)
    buffer.seek(0)
    return buffer.getvalue()
