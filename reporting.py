import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import os
import base64
import io
from fpdf import FPDF
import json

class AMLReporting:
    """Class for generating AML regulatory compliance and internal audit reports"""
    
    def __init__(self):
        """Initialize the reporting system with default parameters"""
        self.report_types = [
            "Suspicious Activity Report (SAR)",
            "Regulatory Compliance Report",
            "Risk Assessment Report",
            "Transaction Monitoring Summary",
            "Customer Due Diligence Report",
            "Custom Report"
        ]
        
        # Default time periods for reporting
        self.time_periods = [
            "Daily", 
            "Weekly", 
            "Monthly", 
            "Quarterly", 
            "Yearly", 
            "Custom"
        ]
        
        # Risk levels for categorization
        self.risk_levels = ["High", "Medium", "Low"]
        
        # Create a directory for reports if it doesn't exist
        if not os.path.exists('reports'):
            os.makedirs('reports')
        
        # Create a directory for report templates if it doesn't exist
        if not os.path.exists('report_templates'):
            os.makedirs('report_templates')
            self._create_default_templates()
    
    def _create_default_templates(self):
        """Create default report templates"""
        templates = {
            "sar_template.json": {
                "title": "Suspicious Activity Report",
                "sections": [
                    "Executive Summary",
                    "Suspicious Transactions Overview",
                    "High-Risk Customer Analysis",
                    "Transaction Patterns",
                    "Recommendations"
                ],
                "required_fields": [
                    "Detection Date",
                    "Reporting Institution",
                    "Suspected Activity Type",
                    "Transaction IDs"
                ]
            },
            "compliance_template.json": {
                "title": "Regulatory Compliance Report",
                "sections": [
                    "Compliance Summary",
                    "Transaction Monitoring Results",
                    "False Positive Analysis",
                    "Remediation Actions",
                    "Compliance Metrics"
                ],
                "required_fields": [
                    "Reporting Period",
                    "Compliance Officer",
                    "Regulatory Framework"
                ]
            }
        }
        
        # Save default templates
        for template_name, template_content in templates.items():
            with open(os.path.join('report_templates', template_name), 'w') as f:
                json.dump(template_content, f, indent=4)
    
    def render_reporting_ui(self):
        """Render the reporting interface in Streamlit"""
        st.title("AML Regulatory Reporting & Audit System")
        
        # Check if results file exists
        has_results = os.path.exists('final_result.csv')
        
        if not has_results:
            st.warning("⚠️ No transaction analysis results found. Please run the transaction monitoring system first.")
            st.info("📊 Sample reports can still be generated for demonstration purposes.")
            if st.button("Generate Sample Data"):
                self._generate_sample_data()
                st.success("Sample data generated successfully!")
                st.experimental_rerun()
        
        # Main tabs
        tab1, tab2, tab3 = st.tabs(["Generate Reports", "Report History", "Settings"])
        
        with tab1:
            self._render_report_generation_ui(has_results)
        
        with tab2:
            self._render_report_history_ui()
            
        with tab3:
            self._render_settings_ui()
    
    def _render_report_generation_ui(self, has_results):
        """Render the report generation interface"""
        st.header("Generate Compliance & Audit Reports")
        
        col1, col2 = st.columns(2)
        
        with col1:
            report_type = st.selectbox("Report Type", self.report_types)
        
        with col2:
            time_period = st.selectbox("Reporting Period", self.time_periods)
        
        # Date selection based on time period
        start_date, end_date = self._handle_date_selection(time_period)
        
        # Report customization
        with st.expander("Report Details", expanded=True):
            report_title = st.text_input("Report Title", f"{report_type} - {time_period}")
            
            col1, col2 = st.columns(2)
            with col1:
                prepared_by = st.text_input("Prepared By", "AML Compliance Officer")
            with col2:
                institution_name = st.text_input("Institution Name", "Sample Financial Institution")
            
            report_description = st.text_area("Description/Notes", 
                                             "This report is generated for compliance with regulatory requirements.")
        
        # Report content selection
        with st.expander("Report Content", expanded=True):
            include_summary = st.checkbox("Include Executive Summary", value=True)
            include_metrics = st.checkbox("Include Key Metrics", value=True)
            include_visualizations = st.checkbox("Include Visualizations", value=True)
            include_transaction_details = st.checkbox("Include Transaction Details", value=True)
            
            if include_transaction_details and has_results:
                num_transactions = st.slider("Number of Transactions to Include", 5, 100, 20)
            
        # Additional fields based on report type
        if report_type == "Suspicious Activity Report (SAR)":
            with st.expander("SAR Specific Information", expanded=True):
                suspected_activity = st.multiselect("Suspected Activity Type", 
                                                  ["Money Laundering", "Terrorist Financing", "Fraud", 
                                                   "Structured Deposits", "Unusual Wire Transfers", "Other"])
                
                if "Other" in suspected_activity:
                    other_activity = st.text_input("Specify Other Activity")
                
                filing_deadline = st.date_input("Filing Deadline", datetime.now() + timedelta(days=14))
        
        elif report_type == "Risk Assessment Report":
            with st.expander("Risk Assessment Parameters", expanded=True):
                risk_factors = st.multiselect("Risk Factors to Include", 
                                             ["Geographic Risk", "Customer Risk", "Transaction Risk", 
                                              "Product/Service Risk", "Delivery Channel Risk"])
                
                risk_methodology = st.radio("Risk Scoring Methodology", ["Standard", "Enhanced", "Custom"])
                
                if risk_methodology == "Custom":
                    st.text_area("Describe Custom Methodology", "")
        
        # Generate Report button
        col1, col2 = st.columns([1, 2])
        with col1:
            report_format = st.radio("Report Format", ["PDF", "Excel", "Both"])
        
        with col2:
            if st.button("Generate Report", key="generate_report", type="primary"):
                # Load data
                if has_results:
                    df = pd.read_csv('final_result.csv')
                else:
                    # Use sample data
                    df = pd.read_csv('sample_results.csv')
                
                # Generate the report
                self._generate_report(
                    df=df,
                    report_type=report_type,
                    report_title=report_title,
                    start_date=start_date,
                    end_date=end_date,
                    prepared_by=prepared_by,
                    institution_name=institution_name,
                    report_description=report_description,
                    include_summary=include_summary,
                    include_metrics=include_metrics,
                    include_visualizations=include_visualizations,
                    include_transaction_details=include_transaction_details,
                    report_format=report_format,
                    num_transactions=num_transactions if 'num_transactions' in locals() else 20
                )
    
    def _render_report_history_ui(self):
        """Render the report history interface"""
        st.header("Report History")
        
        # List all reports in the reports directory
        if os.path.exists('reports'):
            reports = [f for f in os.listdir('reports') if os.path.isfile(os.path.join('reports', f))]
            
            if not reports:
                st.info("No reports have been generated yet.")
            else:
                # Group reports by date
                reports.sort(reverse=True)
                
                for report in reports:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    
                    with col1:
                        st.write(f"📄 {report}")
                    
                    with col2:
                        # View report
                        if report.endswith('.pdf'):
                            if st.button("View", key=f"view_{report}"):
                                with open(os.path.join('reports', report), "rb") as f:
                                    base64_pdf = base64.b64encode(f.read()).decode('utf-8')
                                    pdf_display = f'<iframe src="data:application/pdf;base64,{base64_pdf}" width="700" height="1000" type="application/pdf"></iframe>'
                                    st.markdown(pdf_display, unsafe_allow_html=True)
                        else:
                            if st.button("Preview", key=f"preview_{report}"):
                                # Read Excel file
                                df = pd.read_excel(os.path.join('reports', report))
                                st.dataframe(df)
                    
                    with col3:
                        # Download button
                        with open(os.path.join('reports', report), "rb") as file:
                            st.download_button(
                                label="Download",
                                data=file,
                                file_name=report,
                                mime="application/octet-stream",
                                key=f"download_{report}"
                            )
                    
                    st.divider()
        else:
            st.info("No reports have been generated yet.")
    
    def _render_settings_ui(self):
        """Render the settings interface"""
        st.header("Reporting Settings")
        
        # Report Templates
        with st.expander("Report Templates", expanded=True):
            st.subheader("Manage Report Templates")
            
            # List existing templates
            if os.path.exists('report_templates'):
                templates = [f for f in os.listdir('report_templates') if f.endswith('.json')]
                
                if templates:
                    selected_template = st.selectbox("Select Template to Edit", templates)
                    
                    try:
                        with open(os.path.join('report_templates', selected_template), 'r') as f:
                            template_content = json.load(f)
                        
                        # Edit template
                        template_title = st.text_input("Template Title", template_content.get("title", ""))
                        
                        # Edit sections
                        sections = st.text_area("Sections (one per line)", 
                                              "\n".join(template_content.get("sections", [])))
                        
                        # Edit required fields
                        required_fields = st.text_area("Required Fields (one per line)", 
                                                     "\n".join(template_content.get("required_fields", [])))
                        
                        if st.button("Save Template Changes"):
                            # Update template
                            template_content["title"] = template_title
                            template_content["sections"] = [s.strip() for s in sections.split("\n") if s.strip()]
                            template_content["required_fields"] = [f.strip() for f in required_fields.split("\n") if f.strip()]
                            
                            with open(os.path.join('report_templates', selected_template), 'w') as f:
                                json.dump(template_content, f, indent=4)
                            
                            st.success(f"Template '{selected_template}' updated successfully!")
                    
                    except Exception as e:
                        st.error(f"Error editing template: {str(e)}")
                
                # Create new template
                st.divider()
                st.subheader("Create New Template")
                
                new_template_name = st.text_input("New Template Name (e.g., custom_report.json)")
                if new_template_name and not new_template_name.endswith('.json'):
                    new_template_name += '.json'
                
                if st.button("Create New Template") and new_template_name:
                    if new_template_name in os.listdir('report_templates'):
                        st.error("Template with this name already exists!")
                    else:
                        # Create empty template
                        empty_template = {
                            "title": "Custom Report",
                            "sections": ["Executive Summary", "Findings", "Recommendations"],
                            "required_fields": ["Reporting Period", "Prepared By"]
                        }
                        
                        with open(os.path.join('report_templates', new_template_name), 'w') as f:
                            json.dump(empty_template, f, indent=4)
                        
                        st.success(f"Template '{new_template_name}' created successfully!")
            else:
                st.warning("Report templates directory not found.")
        
        # Compliance Settings
        with st.expander("Compliance Settings", expanded=False):
            st.subheader("Regulatory Framework")
            
            regulatory_framework = st.multiselect(
                "Select Applicable Regulations",
                ["FATF Recommendations", "BSA/AML", "EU AML Directives", "FINRA", "FinCEN", "Custom"],
                default=["FATF Recommendations", "BSA/AML"]
            )
            
            if "Custom" in regulatory_framework:
                custom_regulation = st.text_input("Specify Custom Regulation")
            
            st.subheader("Reporting Thresholds")
            
            col1, col2 = st.columns(2)
            with col1:
                st.number_input("Suspicious Transaction Threshold ($)", value=10000, step=1000)
            with col2:
                st.number_input("High-Risk Transaction Threshold ($)", value=50000, step=5000)
                
            st.subheader("Alert Settings")
            auto_filing = st.checkbox("Enable Automatic SAR Filing Recommendations", value=True)
            alert_frequency = st.selectbox("Alert Frequency for Reports Due", 
                                         ["Daily", "Weekly", "Never"])
                
            if st.button("Save Compliance Settings"):
                st.success("Compliance settings saved successfully!")
    
    def _handle_date_selection(self, time_period):
        """Handle date selection based on time period"""
        today = datetime.now().date()
        
        if time_period == "Custom":
            col1, col2 = st.columns(2)
            with col1:
                start_date = st.date_input("Start Date", today - timedelta(days=30))
            with col2:
                end_date = st.date_input("End Date", today)
        else:
            # Set default dates based on time period
            if time_period == "Daily":
                start_date = today
                end_date = today
            elif time_period == "Weekly":
                start_date = today - timedelta(days=7)
                end_date = today
            elif time_period == "Monthly":
                start_date = today.replace(day=1)
                end_date = today
            elif time_period == "Quarterly":
                month = today.month
                quarter_start_month = 3 * ((month - 1) // 3) + 1
                start_date = today.replace(month=quarter_start_month, day=1)
                end_date = today
            elif time_period == "Yearly":
                start_date = today.replace(month=1, day=1)
                end_date = today
            
            st.info(f"Reporting period: {start_date.strftime('%Y-%m-%d')} to {end_date.strftime('%Y-%m-%d')}")
        
        return start_date, end_date
    
    def _generate_sample_data(self):
        """Generate sample data for demonstration purposes"""
        # Create a sample dataframe
        np.random.seed(42)
        n_samples = 1000
        
        data = {
            'transactionId': [f'TXN{i:06d}' for i in range(1, n_samples+1)],
            'timestamp': [(datetime.now() - timedelta(days=np.random.randint(0, 30))).strftime('%Y-%m-%d %H:%M:%S') for _ in range(n_samples)],
            'amount': np.random.exponential(5000, n_samples),
            'accountType': np.random.choice(['Checking', 'Savings', 'Investment', 'Credit'], n_samples),
            'customerSegment': np.random.choice(['Retail', 'Business', 'Private', 'Corporate'], n_samples),
            'region': np.random.choice(['North', 'South', 'East', 'West', 'International'], n_samples),
            'transactionType': np.random.choice(['Deposit', 'Withdrawal', 'Transfer', 'Payment', 'Exchange'], n_samples),
            'channel': np.random.choice(['Online', 'Mobile', 'Branch', 'ATM', 'Wire'], n_samples)
        }
        
        df = pd.DataFrame(data)
        
        # Add some patterns for suspicious transactions
        # Pattern 1: Multiple small transactions just below reporting threshold
        smurfing_idx = np.random.choice(n_samples, size=int(n_samples*0.03), replace=False)
        df.loc[smurfing_idx, 'amount'] = np.random.uniform(9000, 9999, size=len(smurfing_idx))
        
        # Pattern 2: Unusual large transactions for account type
        large_tx_idx = np.random.choice(n_samples, size=int(n_samples*0.02), replace=False)
        df.loc[large_tx_idx, 'amount'] = np.random.uniform(70000, 100000, size=len(large_tx_idx))
        
        # Pattern 3: High-risk regions
        high_risk_idx = np.random.choice(n_samples, size=int(n_samples*0.05), replace=False)
        df.loc[high_risk_idx, 'region'] = 'International'
        
        # Add prediction and anomaly score columns
        # 1 = suspicious/fraud, 0 = normal
        df['prediction'] = 0
        df.loc[np.concatenate([smurfing_idx, large_tx_idx, high_risk_idx]), 'prediction'] = 1
        
        # Add anomaly scores (higher = more suspicious)
        df['anomaly_score'] = np.random.uniform(0, 0.3, n_samples)
        df.loc[df['prediction'] == 1, 'anomaly_score'] = np.random.uniform(0.6, 1.0, (df['prediction'] == 1).sum())
        
        # Save to CSV
        df.to_csv('sample_results.csv', index=False)
    
    def _generate_report(self, df, report_type, report_title, start_date, end_date, prepared_by, 
                        institution_name, report_description, include_summary, include_metrics,
                        include_visualizations, include_transaction_details, report_format, num_transactions):
        """Generate a report based on the provided parameters"""
        try:
            st.info("Generating report... Please wait.")
            
            # Filter data by date if timestamp column exists
            if 'timestamp' in df.columns:
                df['date'] = pd.to_datetime(df['timestamp']).dt.date
                df_filtered = df[(df['date'] >= start_date) & (df['date'] <= end_date)]
            else:
                df_filtered = df
                st.warning("No timestamp column found in data. Using all transactions.")
            
            # Calculate metrics
            total_transactions = len(df_filtered)
            suspicious_transactions = df_filtered['prediction'].sum()
            suspicious_percentage = (suspicious_transactions / total_transactions * 100) if total_transactions > 0 else 0
            
            # Get top suspicious transactions
            if 'anomaly_score' in df_filtered.columns:
                suspicious_df = df_filtered[df_filtered['prediction'] == 1].sort_values('anomaly_score', ascending=False)
            else:
                suspicious_df = df_filtered[df_filtered['prediction'] == 1]
            
            top_suspicious = suspicious_df.head(num_transactions)
            
            # Generate visualizations
            if include_visualizations:
                fig_col1, fig_col2 = st.columns(2)
                
                with fig_col1:
                    # Pie chart of suspicious vs normal transactions
                    labels = ['Normal', 'Suspicious']
                    values = [(total_transactions - suspicious_transactions), suspicious_transactions]
                    
                    fig = go.Figure(data=[go.Pie(labels=labels, values=values, hole=.3)])
                    fig.update_layout(title_text='Transaction Distribution')
                    st.plotly_chart(fig, use_container_width=True)
                
                with fig_col2:
                    # Time series of transactions
                    if 'timestamp' in df.columns:
                        df_filtered['date'] = pd.to_datetime(df_filtered['timestamp']).dt.date
                        daily_counts = df_filtered.groupby(['date', 'prediction']).size().unstack(fill_value=0)
                        
                        if 1 not in daily_counts.columns:
                            daily_counts[1] = 0
                        if 0 not in daily_counts.columns:
                            daily_counts[0] = 0
                            
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(x=daily_counts.index, y=daily_counts[0], name='Normal'))
                        fig.add_trace(go.Scatter(x=daily_counts.index, y=daily_counts[1], name='Suspicious'))
                        fig.update_layout(title_text='Daily Transaction Trends')
                        st.plotly_chart(fig, use_container_width=True)
            
            # Generate PDF report
            if report_format in ["PDF", "Both"]:
                pdf_path = self._generate_pdf_report(
                    df_filtered, 
                    top_suspicious,
                    report_type,
                    report_title,
                    start_date,
                    end_date,
                    prepared_by,
                    institution_name,
                    report_description,
                    include_summary,
                    include_metrics,
                    include_visualizations,
                    include_transaction_details,
                    total_transactions,
                    suspicious_transactions,
                    suspicious_percentage
                )
                
                st.success(f"PDF report generated successfully: {pdf_path}")
                
                # Provide download button for the PDF
                with open(pdf_path, "rb") as file:
                    st.download_button(
                        label="Download PDF Report",
                        data=file,
                        file_name=os.path.basename(pdf_path),
                        mime="application/pdf"
                    )
            
            # Generate Excel report
            if report_format in ["Excel", "Both"]:
                excel_path = self._generate_excel_report(
                    df_filtered,
                    top_suspicious,
                    report_type,
                    report_title,
                    start_date,
                    end_date,
                    prepared_by,
                    institution_name,
                    report_description
                )
                
                st.success(f"Excel report generated successfully: {excel_path}")
                
                # Provide download button for the Excel file
                with open(excel_path, "rb") as file:
                    st.download_button(
                        label="Download Excel Report",
                        data=file,
                        file_name=os.path.basename(excel_path),
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
            
        except Exception as e:
            st.error(f"Error generating report: {str(e)}")
    
    def _generate_pdf_report(self, df, suspicious_df, report_type, report_title, start_date, end_date, 
                            prepared_by, institution_name, report_description, include_summary, 
                            include_metrics, include_visualizations, include_transaction_details,
                            total_transactions, suspicious_transactions, suspicious_percentage):
        """Generate a PDF report"""
        class AMLReportPDF(FPDF):
            def header(self):
                # Logo
                # self.image('logo.png', 10, 8, 33)
                # Arial bold 15
                self.set_font('Arial', 'B', 15)
                # Move to the right
                self.cell(80)
                # Title
                self.cell(30, 10, report_title, 0, 0, 'C')
                # Line break
                self.ln(20)
            
            def footer(self):
                # Position at 1.5 cm from bottom
                self.set_y(-15)
                # Arial italic 8
                self.set_font('Arial', 'I', 8)
                # Page number
                self.cell(0, 10, f'Page {self.page_no()}/{{nb}}', 0, 0, 'C')
                # Timestamp
                self.cell(0, 10, f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 0, 'R')
        
        # Create PDF object
        pdf = AMLReportPDF()
        pdf.alias_nb_pages()
        pdf.add_page()
        
        # Report header
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, report_title, 0, 1, 'C')
        pdf.ln(5)
        
        # Report metadata
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 10, f"Institution: {institution_name}", 0, 1)
        pdf.cell(0, 10, f"Prepared By: {prepared_by}", 0, 1)
        pdf.cell(0, 10, f"Report Date: {datetime.now().strftime('%Y-%m-%d')}", 0, 1)
        pdf.cell(0, 10, f"Reporting Period: {start_date} to {end_date}", 0, 1)
        pdf.ln(5)
        
        # Report description
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, "Description", 0, 1)
        pdf.set_font('Arial', '', 12)
        pdf.multi_cell(0, 10, report_description)
        pdf.ln(5)
        
        # Executive Summary if included
        if include_summary:
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, "Executive Summary", 0, 1)
            pdf.set_font('Arial', '', 12)
            
            summary_text = f"""
            This report provides an analysis of transactions processed between {start_date} and {end_date}.
            During this period, a total of {total_transactions} transactions were analyzed using our AML detection system.
            The system identified {suspicious_transactions} transactions ({suspicious_percentage:.2f}%) as potentially suspicious.
            """
            
            if report_type == "Suspicious Activity Report (SAR)":
                summary_text += """
                These transactions have been flagged for further review by the compliance team.
                Transactions meeting regulatory thresholds for suspicious activity reporting have been highlighted.
                """
            
            pdf.multi_cell(0, 10, summary_text)
            pdf.ln(5)
        
        # Key Metrics if included
        if include_metrics:
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, "Key Metrics", 0, 1)
            pdf.set_font('Arial', '', 12)
            
            # Metrics table
            pdf.set_fill_color(220, 220, 220)
            pdf.cell(90, 10, "Metric", 1, 0, 'L', 1)
            pdf.cell(90, 10, "Value", 1, 1, 'L', 1)
            
            pdf.cell(90, 10, "Total Transactions", 1)
            pdf.cell(90, 10, f"{total_transactions}", 1, 1)
            
            pdf.cell(90, 10, "Suspicious Transactions", 1)
            pdf.cell(90, 10, f"{suspicious_transactions}", 1, 1)
            
            pdf.cell(90, 10, "Suspicious Transaction Rate", 1)
            pdf.cell(90, 10, f"{suspicious_percentage:.2f}%", 1, 1)
            
            # Additional metrics based on available data
            if 'amount' in df.columns:
                total_amount = df['amount'].sum()
                suspicious_amount = df[df['prediction'] == 1]['amount'].sum() if 'prediction' in df.columns else 0
                
                pdf.cell(90, 10, "Total Transaction Amount", 1)
                pdf.cell(90, 10, f"${total_amount:,.2f}", 1, 1)
                
                pdf.cell(90, 10, "Suspicious Transaction Amount", 1)
                pdf.cell(90, 10, f"${suspicious_amount:,.2f}", 1, 1)
                
                pdf.cell(90, 10, "Percentage of Amount Flagged", 1)
                percentage = (suspicious_amount / total_amount * 100) if total_amount > 0 else 0
                pdf.cell(90, 10, f"{percentage:.2f}%", 1, 1)
            
            pdf.ln(10)
        
        # Visualizations if included
        if include_visualizations:
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, "Visualizations", 0, 1)
            pdf.set_font('Arial', '', 12)
            
            # We need to generate the visualizations and save them as images
            # Create temp directory if it doesn't exist
            if not os.path.exists('temp'):
                os.makedirs('temp')
            
            # 1. Pie chart of suspicious vs normal transactions
            plt.figure(figsize=(8, 6))
            labels = ['Normal', 'Suspicious']
            values = [(total_transactions - suspicious_transactions), suspicious_transactions]
            
            plt.pie(values, labels=labels, autopct='%1.1f%%', startangle=90, colors=['green', 'red'])
            plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle
            plt.title('Transaction Distribution')
            
            pie_chart_path = os.path.join('temp', f'pie_chart_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
            plt.savefig(pie_chart_path)
            plt.close()
            
            # Add pie chart to PDF
            pdf.cell(0, 10, "Distribution of Transactions", 0, 1)
            pdf.image(pie_chart_path, x=30, w=150)
            pdf.ln(5)
            
            # 2. Time series chart of transactions (if timestamp data available)
            if 'timestamp' in df.columns and len(df) > 0:
                plt.figure(figsize=(12, 6))
                
                # Convert timestamp to datetime if it's not already
                if not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
                    df['date'] = pd.to_datetime(df['timestamp']).dt.date
                else:
                    df['date'] = df['timestamp'].dt.date
                
                # Group by date and prediction
                if 'prediction' in df.columns:
                    daily_counts = df.groupby(['date', 'prediction']).size().unstack(fill_value=0)
                    
                    # Ensure both normal and suspicious columns exist
                    if 1 not in daily_counts.columns:
                        daily_counts[1] = 0
                    if 0 not in daily_counts.columns:
                        daily_counts[0] = 0
                    
                    # Sort columns to ensure 0 (normal) is plotted first
                    daily_counts = daily_counts.reindex(columns=[0, 1])
                    
                    # Plot
                    plt.plot(daily_counts.index, daily_counts[0], label='Normal', color='green', marker='o')
                    plt.plot(daily_counts.index, daily_counts[1], label='Suspicious', color='red', marker='x')
                    plt.title('Daily Transaction Trends')
                    plt.xlabel('Date')
                    plt.ylabel('Number of Transactions')
                    plt.legend()
                    plt.grid(True, alpha=0.3)
                    plt.xticks(rotation=45)
                    plt.tight_layout()
                    
                    time_series_path = os.path.join('temp', f'time_series_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
                    plt.savefig(time_series_path)
                    plt.close()
                    
                    # Add time series chart to PDF
                    pdf.add_page()
                    pdf.cell(0, 10, "Daily Transaction Trends", 0, 1)
                    pdf.image(time_series_path, x=10, w=180)
                    pdf.ln(5)
            
            # 3. Amount distribution (if amount data available)
            if 'amount' in df.columns and len(df) > 0:
                plt.figure(figsize=(10, 6))
                
                if 'prediction' in df.columns:
                    # Create histograms with different colors for normal and suspicious
                    plt.hist(df[df['prediction'] == 0]['amount'], bins=30, alpha=0.5, label='Normal', color='green')
                    plt.hist(df[df['prediction'] == 1]['amount'], bins=30, alpha=0.5, label='Suspicious', color='red')
                else:
                    plt.hist(df['amount'], bins=30)
                
                plt.title('Transaction Amount Distribution')
                plt.xlabel('Amount ($)')
                plt.ylabel('Frequency')
                plt.legend()
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                
                amount_dist_path = os.path.join('temp', f'amount_dist_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
                plt.savefig(amount_dist_path)
                plt.close()
                
                # Add amount distribution chart to PDF
                pdf.add_page()
                pdf.cell(0, 10, "Transaction Amount Distribution", 0, 1)
                pdf.image(amount_dist_path, x=10, w=180)
                pdf.ln(5)
            
            # 4. Risk category breakdown (if applicable columns exist)
            risk_columns = ['risk_score', 'risk_level', 'customerSegment', 'region']
            selected_risk_col = None
            
            for col in risk_columns:
                if col in df.columns:
                    selected_risk_col = col
                    break
            
            if selected_risk_col:
                plt.figure(figsize=(10, 6))
                risk_counts = df[selected_risk_col].value_counts()
                
                plt.bar(risk_counts.index.astype(str), risk_counts.values)
                plt.title(f'Breakdown by {selected_risk_col.replace("_", " ").title()}')
                plt.xlabel(selected_risk_col.replace("_", " ").title())
                plt.ylabel('Count')
                plt.xticks(rotation=45)
                plt.grid(True, alpha=0.3)
                plt.tight_layout()
                
                risk_path = os.path.join('temp', f'risk_breakdown_{datetime.now().strftime("%Y%m%d%H%M%S")}.png')
                plt.savefig(risk_path)
                plt.close()
                
                # Add risk breakdown chart to PDF
                pdf.add_page()
                pdf.cell(0, 10, f"Breakdown by {selected_risk_col.replace('_', ' ').title()}", 0, 1)
                pdf.image(risk_path, x=10, w=180)
                pdf.ln(5)
        
        # Transaction Details if included
        if include_transaction_details and len(suspicious_df) > 0:
            pdf.add_page()
            pdf.set_font('Arial', 'B', 14)
            pdf.cell(0, 10, "Suspicious Transaction Details", 0, 1)
            pdf.set_font('Arial', '', 10)
            
            # Table header
            pdf.set_fill_color(220, 220, 220)
            
            # Determine columns to include based on what's available in the data
            columns_to_show = []
            for col in ['transactionId', 'timestamp', 'amount', 'accountType', 'transactionType', 'anomaly_score']:
                if col in suspicious_df.columns:
                    columns_to_show.append(col)
            
            # Limit to at most 5 columns to fit on the page
            if len(columns_to_show) > 5:
                columns_to_show = columns_to_show[:5]
            
            # Calculate column width
            col_width = 180 / len(columns_to_show)
            
            # Print header
            for col in columns_to_show:
                pdf.cell(col_width, 10, col.replace("_", " ").title(), 1, 0, 'C', 1)
            pdf.ln()
            
            # Print data rows
            for _, row in suspicious_df.iterrows():
                for col in columns_to_show:
                    value = str(row[col])
                    # Format amount with $ and commas if it's the amount column
                    if col == 'amount' and isinstance(row[col], (int, float)):
                        value = f"${row[col]:,.2f}"
                    # Truncate long values
                    if len(value) > 20:
                        value = value[:17] + "..."
                    pdf.cell(col_width, 10, value, 1)
                pdf.ln()
            
            pdf.ln(5)
            pdf.set_font('Arial', '', 12)
            pdf.cell(0, 10, f"Total of {len(suspicious_df)} suspicious transactions displayed.", 0, 1)
        
        # Save the report
        report_filename = f"{report_type.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.pdf"
        report_path = os.path.join('reports', report_filename)
        pdf.output(report_path)
        
        return report_path
    
    def _generate_excel_report(self, df, suspicious_df, report_type, report_title, start_date, end_date, 
                              prepared_by, institution_name, report_description):
        """Generate an Excel report with multiple tabs"""
        
        # Create a Pandas Excel writer using XlsxWriter as the engine
        report_filename = f"{report_type.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d%H%M%S')}.xlsx"
        report_path = os.path.join('reports', report_filename)
        
        with pd.ExcelWriter(report_path, engine='xlsxwriter') as writer:
            # Convert timestamp to datetime for better Excel formatting
            if 'timestamp' in df.columns and not pd.api.types.is_datetime64_any_dtype(df['timestamp']):
                df['timestamp'] = pd.to_datetime(df['timestamp'])
            
            if 'timestamp' in suspicious_df.columns and not pd.api.types.is_datetime64_any_dtype(suspicious_df['timestamp']):
                suspicious_df['timestamp'] = pd.to_datetime(suspicious_df['timestamp'])
            
            # Create a worksheet for metadata
            metadata_df = pd.DataFrame({
                'Field': ['Report Title', 'Report Type', 'Institution', 'Prepared By', 
                         'Report Date', 'Start Date', 'End Date', 'Description'],
                'Value': [report_title, report_type, institution_name, prepared_by, 
                         datetime.now().strftime('%Y-%m-%d'), start_date, end_date, report_description]
            })
            
            metadata_df.to_excel(writer, sheet_name='Report Info', index=False)
            
            # Create a worksheet for summary statistics
            total_transactions = len(df)
            suspicious_transactions = len(suspicious_df)
            suspicious_percentage = (suspicious_transactions / total_transactions * 100) if total_transactions > 0 else 0
            
            summary_data = {
                'Metric': ['Total Transactions', 'Suspicious Transactions', 'Suspicious Transaction Rate'],
                'Value': [total_transactions, suspicious_transactions, f"{suspicious_percentage:.2f}%"]
            }
            
            # Add amount-based metrics if available
            if 'amount' in df.columns:
                total_amount = df['amount'].sum()
                suspicious_amount = suspicious_df['amount'].sum() if 'amount' in suspicious_df.columns else 0
                amount_percentage = (suspicious_amount / total_amount * 100) if total_amount > 0 else 0
                
                summary_data['Metric'].extend(['Total Transaction Amount', 'Suspicious Transaction Amount', 
                                              'Percentage of Amount Flagged'])
                summary_data['Value'].extend([f"${total_amount:,.2f}", f"${suspicious_amount:,.2f}", 
                                             f"{amount_percentage:.2f}%"])
            
            summary_df = pd.DataFrame(summary_data)
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Format the summary sheet
            workbook = writer.book
            summary_sheet = writer.sheets['Summary']
            header_format = workbook.add_format({'bold': True, 'bg_color': '#DDDDDD'})
            
            # Apply the header format to the first row
            for col_num, value in enumerate(summary_df.columns.values):
                summary_sheet.write(0, col_num, value, header_format)
            
            # Add suspicious transactions to their own sheet
            if len(suspicious_df) > 0:
                suspicious_df.to_excel(writer, sheet_name='Suspicious Transactions', index=False)
            
            # Add all transactions to their own sheet
            df.to_excel(writer, sheet_name='All Transactions', index=False)
            
            # Create a pivot table of suspicious transactions by type if the data exists
            if 'transactionType' in df.columns and 'prediction' in df.columns:
                pivot_df = pd.pivot_table(df, values='amount', 
                                         index='transactionType',
                                         columns='prediction', 
                                         aggfunc='sum', 
                                         fill_value=0)
                
                # Rename the columns for clarity
                if 1 in pivot_df.columns:
                    pivot_df = pivot_df.rename(columns={0: 'Normal Amount', 1: 'Suspicious Amount'})
                else:
                    pivot_df = pivot_df.rename(columns={0: 'Normal Amount'})
                    pivot_df['Suspicious Amount'] = 0
                
                # Add a total row
                pivot_df.loc['Total'] = pivot_df.sum()
                
                # Write to Excel
                pivot_df.to_excel(writer, sheet_name='Amounts by Type')
        
        return report_path

    def _generate_excel_report(self, df, suspicious_df, report_type, report_title, start_date, end_date, 
                              prepared_by, institution_name, report_description):
        """Generate an Excel report with multiple sheets"""
        # Create a Pandas Excel writer using XlsxWriter as the engine
        report_filename = f"{report_type.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
        report_path = os.path.join('reports', report_filename)
        
        writer = pd.ExcelWriter(report_path, engine='xlsxwriter')
        
        # Get the workbook and worksheet objects
        workbook = writer.book
        
        # Add a summary sheet
        summary_data = {
            'Report Type': [report_type],
            'Report Title': [report_title],
            'Institution': [institution_name],
            'Prepared By': [prepared_by],
            'Report Date': [datetime.now().strftime('%Y-%m-%d')],
            'Start Date': [start_date],
            'End Date': [end_date],
            'Description': [report_description],
            'Total Transactions': [len(df)],
            'Suspicious Transactions': [df['prediction'].sum() if 'prediction' in df.columns else 0],
            'Suspicious Transaction Rate (%)': [(df['prediction'].sum() / len(df) * 100) if 'prediction' in df.columns and len(df) > 0 else 0]
        }
        
        # Add amount metrics if available
        if 'amount' in df.columns:
            summary_data['Total Amount'] = [df['amount'].sum()]
            summary_data['Suspicious Amount'] = [df[df['prediction'] == 1]['amount'].sum() if 'prediction' in df.columns else 0]
            suspicious_amount = df[df['prediction'] == 1]['amount'].sum() if 'prediction' in df.columns else 0
            total_amount = df['amount'].sum() if len(df) > 0 else 0
            summary_data['Suspicious Amount Rate (%)'] = [(suspicious_amount / total_amount * 100) if total_amount > 0 else 0]
        
        # Create summary dataframe and write to Excel
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
        
        # Format the summary worksheet
        summary_sheet = writer.sheets['Summary']
        summary_sheet.set_column('A:A', 25)
        summary_sheet.set_column('B:B', 50)
        
        # Create a format for the header
        header_format = workbook.add_format({
            'bold': True,
            'text_wrap': True,
            'valign': 'top',
            'fg_color': '#D7E4BC',
            'border': 1
        })
        
        # Write all suspicious transactions to a sheet
        if not suspicious_df.empty:
            suspicious_df.to_excel(writer, sheet_name='Suspicious Transactions', index=False)
            
            # Format the suspicious transactions worksheet
            suspicious_sheet = writer.sheets['Suspicious Transactions']
            
            # Write the column headers with the defined format
            for col_num, value in enumerate(suspicious_df.columns.values):
                suspicious_sheet.write(0, col_num, value, header_format)
            
            # Set column widths
            for i, col in enumerate(suspicious_df.columns):
                max_len = max(
                    suspicious_df[col].astype(str).map(len).max(),
                    len(str(col))
                ) + 2
                suspicious_sheet.set_column(i, i, min(max_len, 30))
        
        # Write all transactions to a sheet
        df.to_excel(writer, sheet_name='All Transactions', index=False)
        
        # Format the all transactions worksheet
        all_sheet = writer.sheets['All Transactions']
        
        # Write the column headers with the defined format
        for col_num, value in enumerate(df.columns.values):
            all_sheet.write(0, col_num, value, header_format)
        
        # Set column widths
        for i, col in enumerate(df.columns):
            # Calculate the maximum length for each column
            max_len = max(
                df[col].astype(str).map(len).max(),
                len(str(col))
            ) + 2
            all_sheet.set_column(i, i, min(max_len, 30))
        
        # Create metrics sheet with charts
        metrics_data = {
            'Date': [],
            'Normal Transactions': [],
            'Suspicious Transactions': []
        }
        
        # Group by date if timestamp exists
        if 'timestamp' in df.columns:
            df['date'] = pd.to_datetime(df['timestamp']).dt.date
            daily_counts = df.groupby(['date', 'prediction']).size().unstack(fill_value=0)
            
            if 1 not in daily_counts.columns:
                daily_counts[1] = 0
            if 0 not in daily_counts.columns:
                daily_counts[0] = 0
            
            metrics_data['Date'] = [d.strftime('%Y-%m-%d') for d in daily_counts.index]
            metrics_data['Normal Transactions'] = daily_counts[0].tolist()
            metrics_data['Suspicious Transactions'] = daily_counts[1].tolist()
        
        # Create metrics dataframe and write to Excel
        if metrics_data['Date']:
            metrics_df = pd.DataFrame(metrics_data)
            metrics_df.to_excel(writer, sheet_name='Metrics', index=False)
            
            # Format the metrics worksheet
            metrics_sheet = writer.sheets['Metrics']
            
            # Create a chart
            chart = workbook.add_chart({'type': 'line'})
            
            # Configure the series
            chart.add_series({
                'name': 'Normal Transactions',
                'categories': ['Metrics', 1, 0, len(metrics_data['Date']), 0],
                'values': ['Metrics', 1, 1, len(metrics_data['Date']), 1],
            })
            
            chart.add_series({
                'name': 'Suspicious Transactions',
                'categories': ['Metrics', 1, 0, len(metrics_data['Date']), 0],
                'values': ['Metrics', 1, 2, len(metrics_data['Date']), 2],
            })
            
            # Configure the chart
            chart.set_title({'name': 'Transaction Trends'})
            chart.set_x_axis({'name': 'Date'})
            chart.set_y_axis({'name': 'Number of Transactions'})
            
            # Insert the chart into the metrics worksheet
            metrics_sheet.insert_chart('E2', chart, {'x_scale': 1.5, 'y_scale': 1.5})
        
        # Add risk assessment sheet if this is a risk report
        if report_type == "Risk Assessment Report":
            # Risk by region if 'region' column exists
            if 'region' in df.columns:
                risk_by_region = df.groupby('region')['prediction'].mean().reset_index()
                risk_by_region.columns = ['Region', 'Risk Score']
                risk_by_region['Risk Score'] = risk_by_region['Risk Score'] * 100  # Convert to percentage
                risk_by_region = risk_by_region.sort_values('Risk Score', ascending=False)
                
                risk_by_region.to_excel(writer, sheet_name='Risk Assessment', index=False)
                
                # Format the risk assessment worksheet
                risk_sheet = writer.sheets['Risk Assessment']
                
                # Create a chart
                chart = workbook.add_chart({'type': 'column'})
                
                # Configure the series
                chart.add_series({
                    'name': 'Risk Score (%)',
                    'categories': ['Risk Assessment', 1, 0, len(risk_by_region), 0],
                    'values': ['Risk Assessment', 1, 1, len(risk_by_region), 1],
                })
                
                # Configure the chart
                chart.set_title({'name': 'Risk Score by Region'})
                chart.set_x_axis({'name': 'Region'})
                chart.set_y_axis({'name': 'Risk Score (%)'})
                
                # Insert the chart into the risk assessment worksheet
                risk_sheet.insert_chart('D2', chart, {'x_scale': 1.5, 'y_scale': 1.5})
        
        # Close the Pandas Excel writer and output the Excel file
        writer.close()
        
        return report_path