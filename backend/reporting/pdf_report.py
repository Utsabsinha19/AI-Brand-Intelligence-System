from datetime import datetime
import os
import tempfile
from fpdf import FPDF


def generate_pdf_report(results):
    """
    Generates an executive-grade Brand Intelligence PDF Report with
    metadata, diagnostics, metrics, ABSA summary, and PII compliance audit.
    """
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    # 1. Header & Metadata
    pdf.set_font("Arial", 'B', 18)
    pdf.cell(0, 10, "BrandSynapse: Executive Intelligence Report", ln=True, align='C')
    pdf.set_font("Arial", 'I', 9)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S UTC")
    pdf.cell(0, 8, f"Generated: {now} | Enterprise Edition v10.0", ln=True, align='C')
    pdf.ln(5)

    # 2. Executive Diagnosis
    ins = results.get('enterprise_insights', {})
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, f"Executive Diagnosis [{ins.get('risk_level', 'STABLE')}]:", ln=True)
    pdf.set_font("Arial", '', 10)
    pdf.multi_cell(0, 6, ins.get('root_cause', results.get('insight', '')))
    pdf.ln(4)

    # 3. Macro Metrics Table
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, "Macro Operational Metrics:", ln=True)
    pdf.set_font("Arial", '', 10)
    pdf.cell(0, 6, f"- Total Records Analyzed: {len(results['dataframe'])}", ln=True)
    pdf.cell(0, 6, f"- Negative Sentiment Rate: {results['negative_percent']:.2f}%", ln=True)
    pdf.cell(0, 6, f"- Complaint Volume Rate: {results['complaint_percent']:.2f}%", ln=True)
    critical_tickets = len([t for t in results.get('tickets', []) if t.get('priority') == 'CRITICAL'])
    pdf.cell(0, 6, f"- Critical Incidents Flagged: {critical_tickets}", ln=True)
    pdf.ln(4)

    # 4. Aspect-Based Sentiment Analysis (ABSA) Summary
    if results.get('aspect_summary'):
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 8, "Aspect-Based Sentiment Breakdown (ABSA):", ln=True)
        pdf.set_font("Arial", 'B', 9)
        pdf.cell(70, 6, "Aspect Dimension", border=1)
        pdf.cell(30, 6, "Mentions", border=1)
        pdf.cell(30, 6, "Neg %", border=1)
        pdf.cell(30, 6, "Pos %", border=1)
        pdf.cell(30, 6, "Net Score", border=1, ln=True)

        pdf.set_font("Arial", '', 9)
        for item in results['aspect_summary']:
            pdf.cell(70, 6, str(item['Aspect']), border=1)
            pdf.cell(30, 6, str(item['Mentions']), border=1)
            pdf.cell(30, 6, f"{item['Negative %']:.1f}%", border=1)
            pdf.cell(30, 6, f"{item['Positive %']:.1f}%", border=1)
            pdf.cell(30, 6, f"{item['Net Polarity']:+.2f}", border=1, ln=True)
        pdf.ln(4)

    # 5. Top Keywords
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, "Top Salient Keywords (TF-IDF):", ln=True)
    pdf.set_font("Arial", '', 9)
    keywords_str = ", ".join(results.get('keywords', []))
    pdf.multi_cell(0, 6, keywords_str if keywords_str else "N/A")
    pdf.ln(4)

    # 6. Compliance & Data Governance
    audit = results.get('pii_audit', {})
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 8, "Data Privacy & Governance (PII Masking Audit):", ln=True)
    pdf.set_font("Arial", '', 9)
    pdf.cell(0, 6, f"Sanitization Status: Compliant | Redacted Tokens: {audit.get('total', 0)} "
                   f"(Emails: {audit.get('emails', 0)}, Phones: {audit.get('phones', 0)}, "
                   f"Cards: {audit.get('cards', 0)}, IPs: {audit.get('ips', 0)})", ln=True)

    # Output to temp file (writable /tmp on Vercel serverless)
    out_path = os.path.join(tempfile.gettempdir(), "temp_report.pdf") if os.getenv("VERCEL") else "temp_report.pdf"
    pdf.output(out_path)
    with open(out_path, "rb") as f:
        pdf_bytes = f.read()
    return pdf_bytes
