from fpdf import FPDF
import os

class ReportGenerator:
    def __init__(self):
        pass

    def save_report_to_pdf(self, target_name, implied_value, sector, median_multiple, chart_image_path="temp_chart.png"):
        """
        Generates a simple PDF report for the valuation.
        """
        pdf = FPDF()
        pdf.add_page()
        
        # Title
        pdf.set_font("Arial", 'B', 24)
        pdf.cell(0, 20, f"Valuation Analysis: {target_name}", ln=True, align='C')
        
        pdf.ln(10)
        
        # Methodology Section
        pdf.set_font("Arial", 'B', 16)
        pdf.cell(0, 10, "Executive Summary", ln=True)
        
        pdf.set_font("Arial", '', 12)
        summary_text = (
            f"An analysis of recent M&A activity in the {sector} sector suggests a "
            f"median Price/TVL multiple of {median_multiple:.2f}x.\n\n"
            f"Based on this benchmark, the implied fair value for {target_name} "
            f"is approximately ${implied_value:,.2f}."
        )
        pdf.multi_cell(0, 10, summary_text)
        
        pdf.ln(10)
        
        # Chart
        if os.path.exists(chart_image_path):
            pdf.image(chart_image_path, x=10, w=190)
            pdf.ln(5)
            pdf.set_font("Arial", 'I', 10)
            pdf.cell(0, 10, "Figure 1: Comparative Valuation Scatter Plot", align='C', ln=True)
            
        # Disclaimer
        pdf.ln(20)
        pdf.set_font("Arial", 'I', 8)
        pdf.multi_cell(0, 5, "Disclaimer: This report is for informational purposes only. "
                             "Past performance is not indicative of future results. "
                             "Valuations are estimates based on available public data.")
        
        # Save
        filename = f"{target_name}_Valuation_Report.pdf"
        pdf.output(filename)
        return filename
