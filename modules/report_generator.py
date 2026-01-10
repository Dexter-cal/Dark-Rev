from fpdf import FPDF
from pathlib import Path
from datetime import datetime
from modules.config import Config

class ReportGenerator:
    """Generates professional-looking reports in PDF and HTML formats."""

    def __init__(self, project_name: str):
        self.project_name = project_name
        self.reports_dir = Config.REPORTS_DIR
        self.reports_dir.mkdir(exist_ok=True)

    def generate_pdf_report(self, findings: list):
        """
        Generates a PDF report from a list of findings.

        Args:
            findings (list): A list of findings to include in the report.
        """
        pdf = FPDF()
        pdf.add_page()

        # Header
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, f"Security Report for {self.project_name}", 0, 1, 'C')
        pdf.set_font("Arial", '', 10)
        pdf.cell(0, 10, f"Report generated on: {datetime.now().isoformat()}", 0, 1, 'C')

        # Findings
        pdf.set_font("Arial", 'B', 12)
        pdf.ln(10)
        pdf.cell(0, 10, "Findings", 0, 1)

        pdf.set_font("Arial", '', 10)
        for finding in findings:
            pdf.ln(5)
            pdf.multi_cell(0, 5, f"Command: {finding.get('command', 'N/A')}\nOutput: {finding.get('output', 'N/A')}")

        report_path = self.reports_dir / f"{self.project_name}_report.pdf"
        pdf.output(str(report_path))
        print(f"PDF report saved to: {report_path}")

    def generate_html_report(self, findings: list):
        """
        Generates an HTML report from a list of findings.

        Args:
            findings (list): A list of findings to include in the report.
        """
        html = f"""
        <html>
        <head>
            <title>Security Report for {self.project_name}</title>
        </head>
        <body>
            <h1>Security Report for {self.project_name}</h1>
            <p>Report generated on: {datetime.now().isoformat()}</p>
            <h2>Findings</h2>
        """
        for finding in findings:
            html += f"""
            <div>
                <h3>Command: {finding.get('command', 'N/A')}</h3>
                <pre>{finding.get('output', 'N/A')}</pre>
            </div>
            """
        html += """
        </body>
        </html>
        """
        report_path = self.reports_dir / f"{self.project_name}_report.html"
        with open(report_path, 'w') as f:
            f.write(html)
        print(f"HTML report saved to: {report_path}")
