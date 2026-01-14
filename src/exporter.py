import pandas as pd
import io

class Exporter:
    def __init__(self):
        pass

    def export_to_excel(self, target_name, target_tvl, sector, median_multiple, valuation, sensitivity_df, comps_df):
        """
        Creates a formatted Excel file with multiple sheets.
        """
        output = io.BytesIO()
        writer = pd.ExcelWriter(output, engine='xlsxwriter')
        workbook = writer.book
        
        # Formats
        fmt_currency = workbook.add_format({'num_format': '$#,##0.00'})
        fmt_bold = workbook.add_format({'bold': True})
        fmt_header = workbook.add_format({'bold': True, 'bg_color': '#D3D3D3', 'border': 1})
        
        # --- Sheet 1: Executive Summary ---
        sheet_name = 'Executive Summary'
        worksheet = workbook.add_worksheet(sheet_name)
        
        worksheet.write(0, 0, "Target Protocol", fmt_bold)
        worksheet.write(0, 1, target_name)
        
        worksheet.write(1, 0, "Sector", fmt_bold)
        worksheet.write(1, 1, sector)
        
        worksheet.write(2, 0, "Target TVL", fmt_bold)
        worksheet.write(2, 1, target_tvl, fmt_currency)
        
        worksheet.write(4, 0, "Implied Valuation", fmt_bold)
        worksheet.write(4, 1, valuation, fmt_currency)
        
        worksheet.write(5, 0, "Market Multiple", fmt_bold)
        worksheet.write(5, 1, f"{median_multiple:.2f}x")
        
        # --- Sheet 2: Comparable Transactions ---
        comps_df.to_excel(writer, sheet_name='Comparables', index=False)
        
        # Adjust column widths for Comps
        worksheet_comps = writer.sheets['Comparables']
        for i, col in enumerate(comps_df.columns):
            worksheet_comps.set_column(i, i, 20)
            
        # --- Sheet 3: Sensitivity Matrix ---
        # Write DataFrame
        sensitivity_df.to_excel(writer, sheet_name='Sensitivity Analysis')
        
        writer.close()
        processed_data = output.getvalue()
        return processed_data
