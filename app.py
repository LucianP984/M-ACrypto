import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import os

from src.calculator import MultipleCalculator
from src.report_generator import ReportGenerator

# Page Config
st.set_page_config(page_title="Crypto M&A Analyzer", layout="wide")

# Title & Intro
st.title("💰 Crypto M&A Comparable Analyzer")
st.markdown("""
_Institutional-grade valuation tool for crypto protocols._
This tool calculates **Price/TVL** multiples from historical M&A deals and applies them to your target protocol.
""")

# --- Sidebar ---
st.sidebar.header("1. Target Protocol Details")
target_name = st.sidebar.text_input("Protocol Name", value="New DeFi Protocol")
target_tvl = st.sidebar.number_input("Current TVL ($)", min_value=0.0, value=100_000_000.0, step=1_000_000.0, format="%f")
sector = st.sidebar.selectbox("Sector", ["DEX", "Lending", "NFT Marketplace", "CEX", "Derivatives", "Layer 2", "Other"])

st.sidebar.markdown("---")
st.sidebar.header("2. Valuation Settings")
market_premium = st.sidebar.slider("Market Premium (%)", min_value=-50, max_value=100, value=0)

# --- Main Logic ---

# ... (Previous imports)
from src.analytics import Analytics
from src.exporter import Exporter

# ... (Previous setup code)

@st.cache_data
def load_and_calculate_data():
    calc = MultipleCalculator("data/deals_database.csv")
    df = calc.calculate_multiples()
    return calc, df

if True: # Main block wrapper to avoid indentation issues with creating new files
    # Load data immediately
    calc, df = load_and_calculate_data()

    # --- Sidebar Inputs ---
    # (Keeping sidebar from previous version, implicitly available or re-declared if needed)
    # Re-implementing simplified sidebar for clarity in this snippet context
    
    # --- Main Logic with Tabs ---
    
    tab1, tab2, tab3 = st.tabs(["📊 Valuation Dashboard", "🧠 Deep Dive Analytics", "📥 Export"])
    
    with tab1:
        st.subheader("Peer Group Selection")
        # Interactive Comps Selection
        # Filter by sector first
        sector_df = df[df['Sector'] == sector] if not df[df['Sector'] == sector].empty else df
        
        # Helper for display format
        def format_deal_option(x):
            row = sector_df.loc[x]
            val_str = f"{row['P_TVL_Multiple']:.2f}x" if pd.notnull(row['P_TVL_Multiple']) else "N/A"
            return f"{row['Target_Name']} ({row['Date']}) - {val_str}"

        # Allow user to remove specific outliers (Checkbox list)
        selected_indices = st.multiselect(
            "Select Comparable Deals to Include:",
            options=sector_df.index,
            format_func=format_deal_option,
            default=sector_df.index
        )
        
        # Filter selected comps
        if not selected_indices:
            st.warning("Please select at least one comparable.")
            final_comps = sector_df
        else:
            final_comps = sector_df.loc[selected_indices]
            
        # Recalculate Median
        median_multiple = final_comps['P_TVL_Multiple'].median()
        
        # Valuation Calc
        base_val = target_tvl * median_multiple
        adj_val = base_val * (1 + (market_premium/100))
        
        # Metrics
        c1, c2, c3 = st.columns(3)
        c1.metric("Selected Median Multiple", f"{median_multiple:.2f}x", help=f"Based on {len(final_comps)} deals")
        c2.metric("Base Valuation", f"${base_val:,.0f}")
        c3.metric("Adjusted Valuation", f"${adj_val:,.0f}", delta=f"{market_premium}%")
        
        # Comps Table
        st.dataframe(final_comps[['Date', 'Acquirer', 'Target_Name', 'Deal_Price_USD', 'TvL_at_Deal', 'P_TVL_Multiple']])

    with tab2:
        st.header("📊 Institutional Analytics")
        
        analytics = Analytics()
        
        # Top row: Sensitivity Heatmap
        st.subheader("Sensitivity Analysis Heatmap")
        
        if pd.isna(median_multiple) or median_multiple <= 0:
            st.warning("Insufficient data to generate analytics.")
        else:
            # Generate Matrix
            sens_df = analytics.generate_sensitivity_matrix(median_multiple, target_tvl)
            
            # Create interactive heatmap using Plotly
            fig_heatmap = go.Figure(data=go.Heatmap(
                z=sens_df.values / 1_000_000,  # Convert to millions
                x=sens_df.columns,
                y=sens_df.index,
                colorscale='RdYlGn',
                text=[[f"${val/1_000_000:.1f}M" for val in row] for row in sens_df.values],
                texttemplate="%{text}",
                textfont={"size": 10},
                colorbar=dict(title="Valuation ($M)")
            ))
            
            fig_heatmap.update_layout(
                title="Valuation Sensitivity (TVL × P/TVL Multiple × Market Premium)",
                xaxis_title="P/TVL Multiple",
                yaxis_title="Market Premium",
                height=400
            )
            
            st.plotly_chart(fig_heatmap, width='stretch')
            st.caption("💡 Green = Higher Valuation | Red = Lower Valuation")
        
        st.divider()
        
        # Middle row: Two columns
        col_left, col_right = st.columns(2)
        
        with col_left:
            st.subheader("Football Field Valuation")
            
            if pd.isna(median_multiple) or median_multiple <= 0:
                st.warning("Insufficient data.")
            else:
                # Get ranges
                ff_data = analytics.get_football_field_data(target_tvl, median_multiple, final_comps)
                
                # Create professional football field chart
                fig_ff = go.Figure()
                
                colors = ['#1f77b4', '#2ca02c', '#ff7f0e']
                
                for idx, (label, (low, high)) in enumerate(ff_data.items()):
                    mid = (low + high) / 2
                    
                    # Add bar for range
                    fig_ff.add_trace(go.Bar(
                        y=[label],
                        x=[high - low],
                        base=[low],
                        orientation='h',
                        marker=dict(
                            color=colors[idx % len(colors)],
                            opacity=0.7,
                            line=dict(color='black', width=1)
                        ),
                        name=label,
                        showlegend=False
                    ))
                    
                    # Add midpoint marker
                    fig_ff.add_trace(go.Scatter(
                        y=[label],
                        x=[mid],
                        mode='markers+text',
                        marker=dict(color='white', size=12, symbol='diamond', 
                                   line=dict(color='black', width=2)),
                        text=[f"${mid/1_000_000:.1f}M"],
                        textposition="top center",
                        textfont=dict(size=10, color='black', family='Arial Black'),
                        showlegend=False
                    ))
                
                # Add vertical line for target valuation
                fig_ff.add_vline(x=adj_val, line_dash="dash", line_color="red", 
                                annotation_text=f"Target: ${adj_val/1_000_000:.1f}M",
                                annotation_position="top")
                
                fig_ff.update_layout(
                    title="Valuation Range by Methodology",
                    xaxis_title="Valuation ($)",
                    yaxis_title="",
                    height=300,
                    xaxis=dict(tickformat='$,.0f'),
                    plot_bgcolor='rgba(240,240,240,0.5)'
                )
                
                st.plotly_chart(fig_ff, width='stretch')
        
        with col_right:
            st.subheader("Historical Deal Multiples")
            
            # Box plot of multiples distribution
            valid_comps = final_comps[final_comps['P_TVL_Multiple'].notna()]
            
            if not valid_comps.empty:
                fig_box = go.Figure()
                
                fig_box.add_trace(go.Box(
                    y=valid_comps['P_TVL_Multiple'],
                    name='P/TVL Multiple',
                    marker_color='lightseagreen',
                    boxmean='sd'
                ))
                
                # Add scatter overlay
                fig_box.add_trace(go.Scatter(
                    y=valid_comps['P_TVL_Multiple'],
                    x=[0] * len(valid_comps),
                    mode='markers',
                    marker=dict(size=10, color='rgba(255,100,100,0.6)', 
                               line=dict(color='darkred', width=1)),
                    text=valid_comps['Target_Name'],
                    hovertemplate='%{text}<br>Multiple: %{y:.2f}x<extra></extra>',
                    showlegend=False
                ))
                
                fig_box.update_layout(
                    title="Multiple Distribution",
                    yaxis_title="P/TVL Multiple",
                    height=300,
                    showlegend=False
                )
                
                st.plotly_chart(fig_box, width='stretch')
            else:
                st.info("No valid data for distribution chart")
        
        st.divider()
        
        # Bottom row: Deal timeline
        st.subheader("Deal Activity Timeline")
        
        if not final_comps.empty:
            timeline_df = final_comps[final_comps['P_TVL_Multiple'].notna()].copy()
            timeline_df['Date'] = pd.to_datetime(timeline_df['Date'])
            timeline_df = timeline_df.sort_values('Date')
            
            fig_timeline = go.Figure()
            
            fig_timeline.add_trace(go.Scatter(
                x=timeline_df['Date'],
                y=timeline_df['P_TVL_Multiple'],
                mode='markers+lines',
                marker=dict(
                    size=timeline_df['Deal_Price_USD'] / 5_000_000,  # Size based on deal size
                    color=timeline_df['P_TVL_Multiple'],
                    colorscale='Viridis',
                    showscale=True,
                    colorbar=dict(title="Multiple"),
                    line=dict(color='white', width=1)
                ),
                text=timeline_df['Target_Name'],
                hovertemplate='<b>%{text}</b><br>Date: %{x}<br>Multiple: %{y:.2f}x<extra></extra>',
                line=dict(color='rgba(100,100,100,0.3)', dash='dot')
            ))
            
            fig_timeline.update_layout(
                title="M&A Multiples Over Time",
                xaxis_title="Deal Date",
                yaxis_title="P/TVL Multiple",
                height=350,
                hovermode='closest'
            )
            
            st.plotly_chart(fig_timeline, width='stretch')
            st.caption("💡 Bubble size represents deal value")

    with tab3:
        st.subheader("Export Financial Model")
        
        exporter = Exporter()
        
        # Prepare data for export
        # Re-generate raw sensitivity dataframe (numbers)
        raw_sens_df = analytics.generate_sensitivity_matrix(median_multiple, target_tvl)
        
        if st.button("Download Excel Model"):
            excel_data = exporter.export_to_excel(
                target_name, target_tvl, sector, median_multiple, adj_val, 
                raw_sens_df, final_comps
            )
            
            st.download_button(
                label="📥 Download .xlsx",
                data=excel_data,
                file_name=f"{target_name}_Financial_Model.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        st.info("The Excel model includes the Executive Summary, Comparable Transactions list, and the full Sensitivity Analysis matrix.")


