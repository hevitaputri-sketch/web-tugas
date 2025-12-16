# statistical_analyzer_pro_FINAL.py
import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats
from datetime import datetime
from io import StringIO, BytesIO
import warnings
warnings.filterwarnings("ignore")

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Statistical Analyzer Pro",
    page_icon="📊",
    layout="wide"
)

# =========================================================
# GLOBAL STYLE
# =========================================================
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0d47a1, #1976d2, #42a5f5);
}

.content-box {
    background: white;
    padding: 24px;
    border-radius: 16px;
    margin-bottom: 24px;
    box-shadow: 0 10px 30px rgba(0,0,0,0.15);
}

.takeaway-box {
    background: #f4f8ff;
    border-left: 6px solid #1e88e5;
    padding: 16px;
    border-radius: 10px;
    margin-top: 14px;
    color: black;
    font-size: 15px;
}

h1 { text-align: center; color: white; font-weight: 800; }
h2 { color: #0d47a1; font-weight: 700; }
h3 { color: #1565c0; font-weight: 700; }

.stButton > button {
    background: linear-gradient(90deg,#0d47a1,#1976d2);
    color: white;
    font-weight: 700;
    border-radius: 12px;
    padding: 10px 18px;
}
</style>
""", unsafe_allow_html=True)

sns.set_theme(style="whitegrid", palette=["#1e88e5", "#42a5f5", "#90caf9"])

# =========================================================
# UTILITY FUNCTIONS
# =========================================================
def descriptive_numeric(series):
    series = series.dropna()
    return {
        "Count": len(series),
        "Mean": series.mean(),
        "Median": series.median(),
        "Std Deviation": series.std(),
        "Variance": series.var(),
        "Minimum": series.min(),
        "Maximum": series.max()
    }

def freq_table(series):
    vc = series.value_counts(dropna=False)
    pct = (vc / len(series) * 100).round(2)
    return pd.DataFrame({
        "Category": vc.index.astype(str),
        "Frequency": vc.values,
        "Percentage (%)": pct.values
    })

def corr_strength(r):
    r = abs(r)
    if r < 0.2: return "Very Weak"
    if r < 0.4: return "Weak"
    if r < 0.6: return "Moderate"
    if r < 0.8: return "Strong"
    return "Very Strong"

def is_likert(series):
    vals = series.dropna().unique()
    return all(v in [1,2,3,4,5] for v in vals)

# =========================================================
# TITLE
# =========================================================
st.markdown("<h1>📊 STATISTICAL ANALYZER PRO</h1>", unsafe_allow_html=True)
st.markdown(
    "<p style='text-align:center;color:white;font-size:18px;'>"
    "Advanced Descriptive & Association Analysis for Survey Data</p>",
    unsafe_allow_html=True
)

# =========================================================
# FILE UPLOAD
# =========================================================
st.markdown("<div class='content-box'>", unsafe_allow_html=True)
st.markdown("## 📤 Upload Dataset")
uploaded_file = st.file_uploader(
    "Accepted formats: CSV, Excel (.xlsx, .xls)",
    type=["csv", "xlsx", "xls"]
)
st.markdown("</div>", unsafe_allow_html=True)

if uploaded_file:
    df = pd.read_csv(uploaded_file) if uploaded_file.name.endswith(".csv") else pd.read_excel(uploaded_file)

    st.markdown("<div class='content-box'>", unsafe_allow_html=True)
    st.success("Dataset loaded successfully")
    st.info(f"Rows: {len(df)} | Columns: {len(df.columns)}")
    st.dataframe(df.head(), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # =====================================================
    # VARIABLE SELECTION
    # =====================================================
    st.markdown("<div class='content-box'>", unsafe_allow_html=True)
    st.markdown("## 🔍 Variable Selection")
    x_items = st.multiselect("Select X variables", df.columns)
    y_items = st.multiselect("Select Y variables", df.columns)
    create_total = st.checkbox("Create composite scores", value=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # =====================================================
    # RUN ANALYSIS
    # =====================================================
    if st.button("▶ Run Full Analysis"):
        data = df.copy()
        
        # Storage untuk PDF nanti
        descriptive_results = {}
        chart_images = {}

        if create_total:
            if x_items:
                data["X_total"] = data[x_items].apply(pd.to_numeric, errors="coerce").sum(axis=1)
            if y_items:
                data["Y_total"] = data[y_items].apply(pd.to_numeric, errors="coerce").sum(axis=1)

        # ================= DESCRIPTIVE =================
        st.markdown("## 📊 Descriptive Analysis")
        for col in x_items + y_items + ["X_total", "Y_total"]:
            if col not in data.columns:
                continue

            st.markdown("<div class='content-box'>", unsafe_allow_html=True)
            st.markdown(f"### Variable: {col}")
            series = data[col]

            # Store descriptive stats
            desc_dict = {}
            freq_df = freq_table(series)
            
            if pd.api.types.is_numeric_dtype(series):
                desc = descriptive_numeric(series)
                desc_dict = desc
                st.dataframe(pd.DataFrame(desc.items(), columns=["Statistic","Value"]))

                # Create and save charts
                fig, ax = plt.subplots(1,2, figsize=(12,4))
                sns.histplot(series.dropna(), kde=True, ax=ax[0], color="#1e88e5")
                ax[0].set_title(f"Histogram - {col}")
                sns.boxplot(x=series.dropna(), ax=ax[1], color="#90caf9")
                ax[1].set_title(f"Boxplot - {col}")
                
                # Save to BytesIO for PDF
                img_buffer = BytesIO()
                fig.savefig(img_buffer, format='png', dpi=150, bbox_inches='tight')
                img_buffer.seek(0)
                chart_images[f"{col}_dist"] = img_buffer
                
                st.pyplot(fig)
                plt.close()

                st.markdown(f"""
                <div class="takeaway-box">
                <b>Key Takeaways:</b><br>
                • The histogram reveals the distribution shape and potential skewness.<br>
                • The boxplot highlights the median and identifies possible outliers.<br>
                • Outliers indicate respondents with extreme responses that may affect the mean.
                </div>
                """, unsafe_allow_html=True)

                if is_likert(series):
                    st.markdown("""
                    <div class="takeaway-box">
                    <b>Likert Scale Insight:</b><br>
                    The variable follows a Likert-type scale, allowing ordinal interpretation
                    and supporting non-parametric analysis if normality is violated.
                    </div>
                    """, unsafe_allow_html=True)

            st.dataframe(freq_df)
            
            # Store results for PDF
            descriptive_results[col] = {
                "descriptive": desc_dict,
                "frequency": freq_df
            }
            
            st.markdown("""
            <div class="takeaway-box">
            <b>Frequency Interpretation:</b><br>
            • Dominant categories represent prevailing respondent opinions.<br>
            • Percentage distribution reflects response variability and concentration.
            </div>
            """, unsafe_allow_html=True)

            st.markdown("</div>", unsafe_allow_html=True)

        # ================= NORMALITY =================
        st.markdown("<div class='content-box'>", unsafe_allow_html=True)
        st.markdown("## 🧪 Normality Testing")
        x_norm = stats.shapiro(data["X_total"].dropna()).pvalue if "X_total" in data else 0
        y_norm = stats.shapiro(data["Y_total"].dropna()).pvalue if "Y_total" in data else 0

        st.markdown(f"""
        <div class="takeaway-box">
        <b>Normality Results:</b><br>
        X_total p-value = {x_norm:.4f}<br>
        Y_total p-value = {y_norm:.4f}<br><br>
        If p &gt; 0.05 → data is approximately normal.
        </div>
        """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        # ================= CORRELATION =================
        st.markdown("<div class='content-box'>", unsafe_allow_html=True)
        st.markdown("## 🔗 Association Analysis")

        if x_norm > 0.05 and y_norm > 0.05:
            r, p = stats.pearsonr(data["X_total"], data["Y_total"])
            method = "Pearson Correlation"
            reason = "Both variables are normally distributed and measure linear association."
        else:
            r, p = stats.spearmanr(data["X_total"], data["Y_total"])
            method = "Spearman Rank Correlation"
            reason = "Normality assumption is violated; monotonic relationship is assessed."

        strength = corr_strength(r)
        direction = "Positive" if r > 0 else "Negative"

        # Create and save scatter plot
        fig, ax = plt.subplots(figsize=(8,6))
        ax.scatter(data["X_total"], data["Y_total"], color="#1565c0", alpha=0.7, s=50)
        ax.set_xlabel("X_total", fontsize=12)
        ax.set_ylabel("Y_total", fontsize=12)
        ax.set_title("Correlation Scatter Plot", fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        scatter_buffer = BytesIO()
        fig.savefig(scatter_buffer, format='png', dpi=150, bbox_inches='tight')
        scatter_buffer.seek(0)
        chart_images["scatter"] = scatter_buffer
        
        st.pyplot(fig)
        plt.close()

        st.markdown(f"""
        <div class="takeaway-box">
        <b>Why {method}?</b><br>
        {reason}
        </div>

        <div class="takeaway-box">
        <b>Statistical Interpretation:</b><br>
        • r = {r:.3f} indicates a <b>{strength.lower()}</b> relationship.<br>
        • Direction: <b>{direction}</b>.<br>
        • p-value = {p:.4f} → {"statistically significant" if p < 0.05 else "not statistically significant"} at α = 0.05.<br>
        • The result reflects association, not causality.
        </div>
        """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        # ================= FINAL CONCLUSION =================
        st.markdown("""
        <div class="content-box">
        <h2>Overall Conclusion</h2>
        • Descriptive analysis reveals meaningful response patterns.<br>
        • Composite scores improve measurement reliability.<br>
        • Association analysis identifies interpretable statistical relationships.<br>
        • Results are suitable for academic reports, evaluations, and survey research.
        </div>
        """, unsafe_allow_html=True)

        # ================= EXPORT COMPREHENSIVE PDF REPORT =================
        st.markdown("<div class='content-box'>", unsafe_allow_html=True)
        st.markdown("## 📄 Export Complete Analysis Report")

        pdf_ready = True
        try:
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, Table, TableStyle, PageBreak
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.pagesizes import A4, letter
            from reportlab.lib.units import inch
            from reportlab.lib import colors
            from reportlab.lib.enums import TA_CENTER, TA_LEFT

            buffer = BytesIO()
            doc = SimpleDocTemplate(buffer, pagesize=letter, 
                                   leftMargin=0.75*inch, rightMargin=0.75*inch,
                                   topMargin=0.75*inch, bottomMargin=0.75*inch)
            styles = getSampleStyleSheet()
            story = []

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=24,
                textColor=colors.HexColor('#0d47a1'),
                spaceAfter=12,
                alignment=TA_CENTER,
                fontName='Helvetica-Bold'
            )
            
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading1'],
                fontSize=16,
                textColor=colors.HexColor('#1565c0'),
                spaceAfter=10,
                spaceBefore=12,
                fontName='Helvetica-Bold'
            )

            # Title Page
            story.append(Paragraph("STATISTICAL ANALYSIS REPORT", title_style))
            story.append(Spacer(1, 0.3*inch))
            story.append(Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %H:%M:%S')}", 
                                 styles["Normal"]))
            story.append(Spacer(1, 0.2*inch))
            story.append(Paragraph(f"<b>Dataset:</b> {uploaded_file.name}", styles["Normal"]))
            story.append(Paragraph(f"<b>Total Observations:</b> {len(data)}", styles["Normal"]))
            story.append(Paragraph(f"<b>Variables Analyzed:</b> {len(x_items + y_items)}", styles["Normal"]))
            story.append(PageBreak())

            # ===== DESCRIPTIVE STATISTICS SECTION =====
            story.append(Paragraph("DESCRIPTIVE STATISTICS", heading_style))
            story.append(Spacer(1, 0.15*inch))

            for col, results in descriptive_results.items():
                # Variable header
                story.append(Paragraph(f"<b>Variable: {col}</b>", styles["Heading2"]))
                story.append(Spacer(1, 0.1*inch))

                # Descriptive stats table
                if results["descriptive"]:
                    desc_data = [["Statistic", "Value"]]
                    for stat, val in results["descriptive"].items():
                        desc_data.append([stat, f"{val:.4f}" if isinstance(val, float) else str(val)])
                    
                    desc_table = Table(desc_data, colWidths=[2.5*inch, 2*inch])
                    desc_table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e88e5')),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 11),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                        ('FONTSIZE', (0, 1), (-1, -1), 9),
                        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
                    ]))
                    story.append(desc_table)
                    story.append(Spacer(1, 0.15*inch))

                # Add chart if exists
                if f"{col}_dist" in chart_images:
                    img = Image(chart_images[f"{col}_dist"], width=6*inch, height=2*inch)
                    story.append(img)
                    story.append(Spacer(1, 0.15*inch))

                # Frequency table
                story.append(Paragraph("<b>Frequency Distribution:</b>", styles["Normal"]))
                story.append(Spacer(1, 0.05*inch))
                
                freq_data = [results["frequency"].columns.tolist()]
                for _, row in results["frequency"].iterrows():
                    freq_data.append([str(row["Category"]), str(row["Frequency"]), 
                                    f"{row['Percentage (%)']}%"])
                
                freq_table_obj = Table(freq_data, colWidths=[2*inch, 1.5*inch, 1.5*inch])
                freq_table_obj.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#42a5f5')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('FONTSIZE', (0, 1), (-1, -1), 9)
                ]))
                story.append(freq_table_obj)
                story.append(Spacer(1, 0.2*inch))

            story.append(PageBreak())

            # ===== NORMALITY TEST SECTION =====
            story.append(Paragraph("NORMALITY TESTING", heading_style))
            story.append(Spacer(1, 0.15*inch))
            
            norm_data = [
                ["Variable", "Shapiro-Wilk p-value", "Interpretation"],
                ["X_total", f"{x_norm:.4f}", "Normal" if x_norm > 0.05 else "Not Normal"],
                ["Y_total", f"{y_norm:.4f}", "Normal" if y_norm > 0.05 else "Not Normal"]
            ]
            
            norm_table = Table(norm_data, colWidths=[2*inch, 2*inch, 2*inch])
            norm_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e88e5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
            ]))
            story.append(norm_table)
            story.append(Spacer(1, 0.15*inch))
            
            story.append(Paragraph(
                "<b>Note:</b> p-value > 0.05 indicates the data is approximately normally distributed.",
                styles["Normal"]
            ))
            story.append(Spacer(1, 0.3*inch))

            # ===== CORRELATION ANALYSIS SECTION =====
            story.append(Paragraph("ASSOCIATION ANALYSIS", heading_style))
            story.append(Spacer(1, 0.15*inch))
            
            story.append(Paragraph(f"<b>Method Used:</b> {method}", styles["Normal"]))
            story.append(Paragraph(f"<b>Rationale:</b> {reason}", styles["Normal"]))
            story.append(Spacer(1, 0.15*inch))
            
            # Correlation results table
            corr_data = [
                ["Statistic", "Value"],
                ["Correlation Coefficient (r)", f"{r:.4f}"],
                ["p-value", f"{p:.4f}"],
                ["Direction", direction],
                ["Strength", strength],
                ["Significance (α=0.05)", "Significant" if p < 0.05 else "Not Significant"]
            ]
            
            corr_table = Table(corr_data, colWidths=[3*inch, 2.5*inch])
            corr_table.setStyle(TableStyle([
                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1e88e5')),
                ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, 0), 11),
                ('BOTTOMPADDING', (0, 0), (-1, 0), 10),
                ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                ('FONTSIZE', (0, 1), (-1, -1), 10),
                ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f0f0f0')])
            ]))
            story.append(corr_table)
            story.append(Spacer(1, 0.2*inch))

            # Add scatter plot
            if "scatter" in chart_images:
                story.append(Paragraph("<b>Correlation Scatter Plot:</b>", styles["Normal"]))
                story.append(Spacer(1, 0.1*inch))
                img = Image(chart_images["scatter"], width=5.5*inch, height=4*inch)
                story.append(img)
                story.append(Spacer(1, 0.2*inch))

            # Interpretation
            story.append(Paragraph("<b>Interpretation:</b>", styles["Heading3"]))
            interpretation = f"""
            The correlation coefficient of r = {r:.3f} indicates a <b>{strength.lower()}</b> 
            {direction.lower()} relationship between X_total and Y_total. 
            With a p-value of {p:.4f}, this relationship is 
            {"<b>statistically significant</b>" if p < 0.05 else "<b>not statistically significant</b>"} 
            at the α = 0.05 level. This suggests that 
            {"there is sufficient evidence to conclude an association exists" if p < 0.05 
             else "there is insufficient evidence to conclude a meaningful association"}
            between the variables in the population.
            """
            story.append(Paragraph(interpretation, styles["Normal"]))
            story.append(PageBreak())

            # ===== CONCLUSION SECTION =====
            story.append(Paragraph("OVERALL CONCLUSION", heading_style))
            story.append(Spacer(1, 0.15*inch))
            
            conclusion_text = f"""
            <b>Summary of Findings:</b><br/>
            <br/>
            1. <b>Descriptive Analysis:</b> The analysis examined {len(descriptive_results)} variables, 
            revealing meaningful patterns in the response distribution. Central tendency measures 
            (mean, median) and variability indicators (standard deviation, range) provide comprehensive 
            insight into data characteristics.<br/>
            <br/>
            2. <b>Data Quality:</b> Normality testing indicated that the composite scores were 
            {"normally distributed" if (x_norm > 0.05 and y_norm > 0.05) else "not normally distributed"}, 
            which informed the selection of {method} for association analysis.<br/>
            <br/>
            3. <b>Association Findings:</b> The {method.lower()} revealed a {strength.lower()} 
            {direction.lower()} relationship (r = {r:.3f}, p = {p:.4f}) between the X and Y variables. 
            This relationship is {"statistically significant" if p < 0.05 else "not statistically significant"}, 
            {"suggesting a reliable pattern in the data" if p < 0.05 else "indicating no reliable pattern could be established"}.<br/>
            <br/>
            4. <b>Practical Implications:</b> These findings provide empirical evidence that can inform 
            decision-making processes, policy development, or further research directions. 
            {"The significant correlation suggests that interventions targeting X may influence Y." if p < 0.05 
             else "The lack of significant correlation suggests these variables operate independently."}<br/>
            <br/>
            <b>Limitations:</b> This analysis represents correlational findings and cannot establish 
            causality. Additional confounding variables may exist that were not measured in this study.<br/>
            <br/>
            <b>Recommendations:</b> Results are suitable for inclusion in academic reports, research papers, 
            evaluation studies, and survey documentation. Further investigation with experimental designs 
            may help establish causal relationships if warranted.
            """
            story.append(Paragraph(conclusion_text, styles["Normal"]))

            # Build PDF
            doc.build(story)
            buffer.seek(0)

        except Exception as e:
            pdf_ready = False
            pdf_error = str(e)
            st.error(f"PDF generation error: {pdf_error}")

        # ===== DOWNLOAD BUTTON =====
        if pdf_ready:
            st.success("✅ Complete analysis report generated successfully!")
            st.download_button(
                label="📄 Download Complete PDF Report (with charts & tables)",
                data=buffer,
                file_name=f"statistical_analysis_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf",
                mime="application/pdf"
            )
        else:
            st.warning("PDF generation failed. Please ensure reportlab is installed: pip install reportlab")

        st.markdown("</div>", unsafe_allow_html=True)