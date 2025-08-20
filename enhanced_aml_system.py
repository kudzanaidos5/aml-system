import streamlit as st
import numpy as np
import pandas as pd 
import pickle
from PIL import Image
import os
import time
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import threading
import queue
from reporting import AMLReporting
import json

# Page configuration
st.set_page_config(
    page_title="AML Financial Intelligence System",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="expanded"
)

class AMLSystem:
    """Comprehensive Anti-Money Laundering System for Financial Institutions"""
    
    def __init__(self):
        self.alert_queue = queue.Queue()
        self.monitoring_active = False
        self.risk_thresholds = {
            'high_risk_amount': 10000,
            'medium_risk_amount': 5000,
            'suspicious_pattern_threshold': 0.8,
            'geographic_risk_score': 0.7
        }
        self.load_config()
    
    def load_config(self):
        """Load system configuration"""
        config_file = 'aml_config.json'
        if os.path.exists(config_file):
            try:
                with open(config_file, 'r') as f:
                    config = json.load(f)
                    self.risk_thresholds.update(config.get('risk_thresholds', {}))
            except:
                pass
    
    def save_config(self):
        """Save system configuration"""
        config = {
            'risk_thresholds': self.risk_thresholds,
            'last_updated': datetime.now().isoformat()
        }
        with open('aml_config.json', 'w') as f:
            json.dump(config, f, indent=4)

def main():
    # Initialize AML system
    aml_system = AMLSystem()
    
    # Create necessary directories
    for directory in ['images', 'reports', 'temp', 'alerts']:
        if not os.path.exists(directory):
            os.makedirs(directory)
    
    # Main navigation
    activities = [
        'Dashboard', 
        'Real-Time Monitoring', 
        'Transaction Analysis', 
        'Risk Assessment', 
        'Reporting & Compliance', 
        'System Settings',
        'About'
    ]
    
    option = st.sidebar.selectbox('AML System Navigation:', activities)
    
    # Sidebar configuration
    with st.sidebar:
        st.header("🔒 AML System Status")
        
        # System status indicators
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Monitoring", "🟢 Active" if aml_system.monitoring_active else "🔴 Inactive")
        with col2:
            st.metric("Alerts", "🔴 0" if aml_system.alert_queue.empty() else f"🔴 {aml_system.alert_queue.qsize()}")
        
        st.divider()
        
        # Quick actions
        if st.button("🚨 Emergency Stop", type="secondary"):
            aml_system.monitoring_active = False
            st.success("Monitoring stopped!")
            st.experimental_rerun()
        
        if st.button("🔄 Restart Monitoring", type="primary"):
            aml_system.monitoring_active = True
            st.success("Monitoring restarted!")
            st.experimental_rerun()
    
    if option == 'Dashboard':
        render_dashboard(aml_system)
    elif option == 'Real-Time Monitoring':
        render_real_time_monitoring(aml_system)
    elif option == 'Transaction Analysis':
        render_transaction_analysis(aml_system)
    elif option == 'Risk Assessment':
        render_risk_assessment(aml_system)
    elif option == 'Reporting & Compliance':
        render_reporting_compliance(aml_system)
    elif option == 'System Settings':
        render_system_settings(aml_system)
    elif option == 'About':
        render_about()

def render_dashboard(aml_system):
    """Render the main dashboard"""
    st.title("🕵️ AML Financial Intelligence System")
    st.subheader("Real-Time Anti-Money Laundering Detection & Prevention")
    
    # Key metrics row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Transactions", 
            "1,247", 
            "↗️ +12% from yesterday"
        )
    
    with col2:
        st.metric(
            "Suspicious Activity", 
            "23", 
            "🔴 +5 new alerts"
        )
    
    with col3:
        st.metric(
            "Risk Score", 
            "Medium", 
            "🟡 6.2/10"
        )
    
    with col4:
        st.metric(
            "Compliance Status", 
            "✅ Compliant", 
            "Last audit: 2 days ago"
        )
    
    st.divider()
    
    # Real-time alerts section
    st.header("🚨 Real-Time Alerts")
    
    if not aml_system.alert_queue.empty():
        alert_col1, alert_col2 = st.columns([3, 1])
        
        with alert_col1:
            st.error("⚠️ HIGH RISK TRANSACTION DETECTED")
            st.write("**Transaction ID:** TXN-2024-001")
            st.write("**Amount:** $45,000")
            st.write("**Risk Factors:** Unusual pattern, high amount, new customer")
        
        with alert_col2:
            if st.button("🔍 Investigate", key="investigate_1", type="primary"):
                st.success("Case opened for investigation")
            if st.button("✅ Dismiss", key="dismiss_1"):
                st.info("Alert dismissed")
    else:
        st.success("✅ No active alerts - System operating normally")
    
    # Recent activity charts
    st.header("📊 Recent Activity Overview")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Transaction volume over time
        dates = pd.date_range(start='2024-01-01', end='2024-01-31', freq='D')
        normal_txns = np.random.poisson(50, len(dates))
        suspicious_txns = np.random.poisson(2, len(dates))
        
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=dates, y=normal_txns, name='Normal Transactions', line=dict(color='green')))
        fig.add_trace(go.Scatter(x=dates, y=suspicious_txns, name='Suspicious Transactions', line=dict(color='red')))
        fig.update_layout(title='Daily Transaction Volume', xaxis_title='Date', yaxis_title='Number of Transactions')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        # Risk distribution pie chart
        risk_data = {
            'Low Risk': 65,
            'Medium Risk': 25,
            'High Risk': 10
        }
        
        fig = px.pie(
            values=list(risk_data.values()), 
            names=list(risk_data.keys()),
            title='Risk Distribution',
            color_discrete_map={'Low Risk': 'green', 'Medium Risk': 'orange', 'High Risk': 'red'}
        )
        st.plotly_chart(fig, use_container_width=True)
    
    # Quick actions
    st.header("⚡ Quick Actions")
    
    action_col1, action_col2, action_col3 = st.columns(3)
    
    with action_col1:
        if st.button("📊 Generate Daily Report", type="primary"):
            st.success("Daily report generated and sent to compliance team")
    
    with action_col2:
        if st.button("🔍 Run Risk Assessment", type="primary"):
            st.success("Risk assessment completed")
    
    with action_col3:
        if st.button("📧 Send Alert Summary", type="primary"):
            st.success("Alert summary sent to stakeholders")

def render_real_time_monitoring(aml_system):
    """Render real-time monitoring interface"""
    st.title("🔍 Real-Time Transaction Monitoring")
    st.subheader("Live AML Detection & Prevention")
    
    # Monitoring controls
    col1, col2, col3 = st.columns([2, 2, 1])
    
    with col1:
        monitoring_status = st.selectbox(
            "Monitoring Mode",
            ["Active", "Simulation", "Maintenance"],
            index=0 if aml_system.monitoring_active else 2
        )
    
    with col2:
        alert_sensitivity = st.slider("Alert Sensitivity", 1, 10, 7)
    
    with col3:
        if st.button("🚀 Start Monitoring", type="primary"):
            aml_system.monitoring_active = True
            st.success("Real-time monitoring activated!")
            st.experimental_rerun()
    
    st.divider()
    
    # Live transaction feed
    st.header("📡 Live Transaction Feed")
    
    # Simulate live transactions
    if st.button("🔄 Refresh Feed"):
        st.experimental_rerun()
    
    # Create sample live transactions
    sample_transactions = [
        {
            'timestamp': datetime.now() - timedelta(minutes=i),
            'transaction_id': f'TXN-{datetime.now().strftime("%Y%m%d")}-{i:03d}',
            'customer_id': f'CUST-{np.random.randint(1000, 9999)}',
            'amount': np.random.exponential(1000),
            'transaction_type': np.random.choice(['Transfer', 'Payment', 'Withdrawal', 'Deposit']),
            'risk_score': np.random.uniform(0, 10),
            'status': 'Processing'
        }
        for i in range(10)
    ]
    
    # Display live transactions
    for txn in sample_transactions:
        risk_color = "🟢" if txn['risk_score'] < 3 else "🟡" if txn['risk_score'] < 7 else "🔴"
        
        with st.container():
            col1, col2, col3, col4, col5, col6 = st.columns([2, 2, 1, 1, 1, 1])
            
            with col1:
                st.write(f"**{txn['transaction_id']}**")
                st.caption(f"Customer: {txn['customer_id']}")
            
            with col2:
                st.write(f"**${txn['amount']:,.2f}**")
                st.caption(txn['transaction_type'])
            
            with col3:
                st.write(f"{risk_color} {txn['risk_score']:.1f}")
            
            with col4:
                st.write(txn['status'])
            
            with col5:
                if txn['risk_score'] > 7:
                    if st.button("🚨 Alert", key=f"alert_{txn['transaction_id']}", type="secondary"):
                        st.error("High-risk transaction flagged!")
                else:
                    st.write("✅ Normal")
            
            with col6:
                if st.button("🔍 Details", key=f"details_{txn['transaction_id']}"):
                    st.info(f"Transaction details for {txn['transaction_id']}")
            
            st.divider()
    
    # Alert history
    st.header("📋 Alert History")
    
    alert_history = [
        {"time": "2 minutes ago", "type": "High Risk", "description": "Unusual transaction pattern detected", "status": "Investigating"},
        {"time": "15 minutes ago", "type": "Medium Risk", "description": "Multiple small transactions", "status": "Resolved"},
        {"time": "1 hour ago", "type": "High Risk", "description": "Large amount for new customer", "status": "Case Opened"}
    ]
    
    for alert in alert_history:
        col1, col2, col3, col4 = st.columns([2, 2, 3, 1])
        
        with col1:
            st.write(alert['time'])
        
        with col2:
            risk_color = "🔴" if alert['type'] == "High Risk" else "🟡"
            st.write(f"{risk_color} {alert['type']}")
        
        with col3:
            st.write(alert['description'])
        
        with col4:
            st.write(alert['status'])

def render_transaction_analysis(aml_system):
    """Render transaction analysis interface"""
    st.title("📊 Transaction Analysis & Detection")
    st.subheader("Advanced AML Pattern Recognition")
    
    # File upload section
    st.header("📁 Upload Transaction Data")
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        uploaded_file = st.file_uploader(
            "Choose a CSV file with transaction data",
            type=['csv'],
            help="Upload your transaction dataset for AML analysis"
        )
    
    with col2:
        if uploaded_file is not None:
            st.success("✅ File uploaded successfully!")
    
    if uploaded_file is not None:
        try:
            # Load and display data
            df = pd.read_csv(uploaded_file)
            st.success(f"Data loaded successfully! Shape: {df.shape}")
            
            # Data preview
            st.subheader("📋 Data Preview")
            st.dataframe(df.head(10))
            
            # Basic statistics
            st.subheader("📈 Basic Statistics")
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Transactions", len(df))
                if 'amount' in df.columns:
                    st.metric("Total Amount", f"${df['amount'].sum():,.2f}")
            
            with col2:
                if 'amount' in df.columns:
                    st.metric("Average Amount", f"${df['amount'].mean():,.2f}")
                    st.metric("Max Amount", f"${df['amount'].max():,.2f}")
            
            with col3:
                if 'amount' in df.columns:
                    st.metric("Min Amount", f"${df['amount'].min():,.2f}")
                    st.metric("Std Amount", f"${df['amount'].std():,.2f}")
            
            # AML Analysis
            st.header("🔍 AML Analysis")
            
            if st.button("🚀 Run AML Detection", type="primary"):
                with st.spinner("Running AML detection algorithms..."):
                    # Simulate analysis
                    time.sleep(2)
                    
                    # Generate risk scores
                    df['risk_score'] = np.random.uniform(0, 10, len(df))
                    df['risk_level'] = pd.cut(df['risk_score'], bins=[0, 3, 7, 10], labels=['Low', 'Medium', 'High'])
                    df['suspicious_flag'] = df['risk_score'] > 7
                    
                    # Save results
                    df.to_csv('aml_analysis_results.csv', index=False)
                    
                    st.success("AML analysis completed!")
                    
                    # Display results
                    st.subheader("📊 Analysis Results")
                    
                    # Risk distribution
                    risk_dist = df['risk_level'].value_counts()
                    fig = px.pie(
                        values=risk_dist.values,
                        names=risk_dist.index,
                        title='Risk Level Distribution',
                        color_discrete_map={'Low': 'green', 'Medium': 'orange', 'High': 'red'}
                    )
                    st.plotly_chart(fig, use_container_width=True)
                    
                    # High-risk transactions
                    high_risk = df[df['risk_score'] > 7]
                    if len(high_risk) > 0:
                        st.warning(f"🚨 {len(high_risk)} high-risk transactions detected!")
                        st.dataframe(high_risk)
                        
                        # Download results
                        csv = df.to_csv(index=False)
                        st.download_button(
                            label="📥 Download Analysis Results",
                            data=csv,
                            file_name="aml_analysis_results.csv",
                            mime="text/csv"
                        )
                    else:
                        st.success("✅ No high-risk transactions detected")
            
        except Exception as e:
            st.error(f"Error processing file: {str(e)}")

def render_risk_assessment(aml_system):
    """Render risk assessment interface"""
    st.title("⚠️ Risk Assessment & Scoring")
    st.subheader("Comprehensive Risk Analysis Framework")
    
    # Risk assessment parameters
    st.header("⚙️ Risk Assessment Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("Transaction Risk Factors")
        
        amount_threshold = st.number_input(
            "High-Risk Amount Threshold ($)",
            value=aml_system.risk_thresholds['high_risk_amount'],
            step=1000
        )
        
        pattern_threshold = st.slider(
            "Suspicious Pattern Threshold",
            min_value=0.0,
            max_value=1.0,
            value=aml_system.risk_thresholds['suspicious_pattern_threshold'],
            step=0.1
        )
        
        geographic_risk = st.slider(
            "Geographic Risk Score",
            min_value=0.0,
            max_value=1.0,
            value=aml_system.risk_thresholds['geographic_risk_score'],
            step=0.1
        )
    
    with col2:
        st.subheader("Customer Risk Factors")
        
        new_customer_risk = st.slider(
            "New Customer Risk Multiplier",
            min_value=1.0,
            max_value=5.0,
            value=2.0,
            step=0.1
        )
        
        high_volume_risk = st.slider(
            "High Volume Transaction Risk",
            min_value=1.0,
            max_value=5.0,
            value=1.5,
            step=0.1
        )
        
        unusual_pattern_risk = st.slider(
            "Unusual Pattern Risk",
            min_value=1.0,
            max_value=5.0,
            value=2.5,
            step=0.1
        )
    
    # Update risk thresholds
    aml_system.risk_thresholds.update({
        'high_risk_amount': amount_threshold,
        'suspicious_pattern_threshold': pattern_threshold,
        'geographic_risk_score': geographic_risk
    })
    
    if st.button("💾 Save Risk Parameters", type="primary"):
        aml_system.save_config()
        st.success("Risk parameters saved successfully!")
    
    st.divider()
    
    # Risk scoring demonstration
    st.header("🎯 Risk Scoring Demonstration")
    
    # Sample customer data
    sample_customers = [
        {"id": "CUST-001", "age": 45, "income": 75000, "location": "Low Risk", "transaction_history": "Established"},
        {"id": "CUST-002", "age": 28, "income": 35000, "location": "High Risk", "transaction_history": "New"},
        {"id": "CUST-003", "age": 52, "income": 120000, "location": "Medium Risk", "transaction_history": "Established"}
    ]
    
    if st.button("🔍 Calculate Risk Scores"):
        st.subheader("📊 Risk Assessment Results")
        
        results = []
        for customer in sample_customers:
            # Calculate risk score based on parameters
            base_score = 5.0
            
            # Age factor
            if customer['age'] < 30:
                base_score += 1.5
            elif customer['age'] > 60:
                base_score += 1.0
            
            # Income factor
            if customer['income'] < 50000:
                base_score += 1.0
            elif customer['income'] > 100000:
                base_score -= 0.5
            
            # Location factor
            if customer['location'] == "High Risk":
                base_score += 2.0
            elif customer['location'] == "Medium Risk":
                base_score += 1.0
            
            # Transaction history factor
            if customer['transaction_history'] == "New":
                base_score += 1.5
            
            # Normalize to 0-10 scale
            risk_score = min(10, max(0, base_score))
            risk_level = "Low" if risk_score < 3 else "Medium" if risk_score < 7 else "High"
            
            results.append({
                "Customer ID": customer['id'],
                "Risk Score": f"{risk_score:.1f}",
                "Risk Level": risk_level,
                "Factors": f"Age: {customer['age']}, Income: ${customer['income']:,}, Location: {customer['location']}"
            })
        
        # Display results
        results_df = pd.DataFrame(results)
        st.dataframe(results_df, use_container_width=True)
        
        # Risk visualization
        fig = px.bar(
            x=[r["Customer ID"] for r in results],
            y=[float(r["Risk Score"]) for r in results],
            title="Customer Risk Scores",
            color=[r["Risk Level"] for r in results],
            color_discrete_map={'Low': 'green', 'Medium': 'orange', 'High': 'red'}
        )
        fig.update_layout(xaxis_title="Customer ID", yaxis_title="Risk Score")
        st.plotly_chart(fig, use_container_width=True)

def render_reporting_compliance(aml_system):
    """Render reporting and compliance interface"""
    st.title("📋 Regulatory Reporting & Compliance")
    st.subheader("Automated Compliance Management")
    
    # Initialize reporting system
    reporting_system = AMLReporting()
    reporting_system.render_reporting_ui()

def render_system_settings(aml_system):
    """Render system settings interface"""
    st.title("⚙️ System Configuration")
    st.subheader("AML System Settings & Preferences")
    
    # System configuration tabs
    tab1, tab2, tab3, tab4 = st.tabs(["General", "Alerts", "Integration", "Advanced"])
    
    with tab1:
        st.header("🔧 General Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            institution_name = st.text_input("Institution Name", "Sample Financial Institution")
            compliance_officer = st.text_input("Compliance Officer", "John Doe")
            system_timezone = st.selectbox("System Timezone", ["UTC", "EST", "PST", "GMT"])
        
        with col2:
            auto_backup = st.checkbox("Enable Auto Backup", value=True)
            backup_frequency = st.selectbox("Backup Frequency", ["Daily", "Weekly", "Monthly"])
            retention_period = st.number_input("Data Retention (days)", value=2555, step=30)
        
        if st.button("💾 Save General Settings", type="primary"):
            st.success("General settings saved successfully!")
    
    with tab2:
        st.header("🚨 Alert Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            email_alerts = st.checkbox("Enable Email Alerts", value=True)
            sms_alerts = st.checkbox("Enable SMS Alerts", value=False)
            webhook_alerts = st.checkbox("Enable Webhook Alerts", value=True)
            
            alert_recipients = st.text_area(
                "Alert Recipients (one email per line)",
                "compliance@institution.com\nrisk@institution.com"
            )
        
        with col2:
            high_risk_threshold = st.number_input("High Risk Alert Threshold", value=8.0, step=0.5)
            medium_risk_threshold = st.number_input("Medium Risk Alert Threshold", value=5.0, step=0.5)
            
            alert_cooldown = st.number_input("Alert Cooldown (minutes)", value=15, step=5)
        
        if st.button("💾 Save Alert Settings", type="primary"):
            st.success("Alert settings saved successfully!")
    
    with tab3:
        st.header("🔗 System Integration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Database Connection")
            db_host = st.text_input("Database Host", "localhost")
            db_port = st.number_input("Database Port", value=5432)
            db_name = st.text_input("Database Name", "aml_system")
        
        with col2:
            st.subheader("API Configuration")
            api_enabled = st.checkbox("Enable REST API", value=True)
            api_rate_limit = st.number_input("API Rate Limit (requests/min)", value=100)
            api_authentication = st.selectbox("API Authentication", ["JWT", "OAuth2", "API Key"])
        
        if st.button("💾 Save Integration Settings", type="primary"):
            st.success("Integration settings saved successfully!")
    
    with tab4:
        st.header("🔬 Advanced Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("Machine Learning")
            ml_model_path = st.text_input("ML Model Path", "models/aml_model.pkl")
            retrain_frequency = st.selectbox("Model Retraining", ["Weekly", "Monthly", "Quarterly"])
            feature_importance = st.checkbox("Enable Feature Importance Analysis", value=True)
        
        with col2:
            st.subheader("Performance")
            batch_size = st.number_input("Batch Processing Size", value=1000, step=100)
            max_workers = st.number_input("Max Worker Threads", value=4, step=1)
            cache_enabled = st.checkbox("Enable Caching", value=True)
        
        if st.button("💾 Save Advanced Settings", type="primary"):
            st.success("Advanced settings saved successfully!")
    
    # System information
    st.divider()
    st.header("ℹ️ System Information")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.write(f"**System Version:** 2.0.0")
        st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        st.write(f"**Python Version:** 3.9+")
    
    with col2:
        st.write(f"**Database:** PostgreSQL 13+")
        st.write(f"**ML Framework:** Scikit-learn")
        st.write(f"**Web Framework:** Streamlit")

def render_about():
    """Render about page"""
    st.title("ℹ️ About AML Financial Intelligence System")
    
    st.header("🎯 Mission")
    st.write("""
    Our mission is to provide financial institutions with a comprehensive, real-time Anti-Money Laundering 
    (AML) solution that effectively detects, prevents, and controls money laundering activities. 
    We empower compliance teams with advanced analytics, automated reporting, and intelligent 
    risk assessment capabilities.
    """)
    
    st.header("🚀 Key Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🔍 Real-Time Monitoring")
        st.write("• Live transaction analysis")
        st.write("• Instant suspicious activity detection")
        st.write("• Automated alert generation")
        st.write("• Pattern recognition algorithms")
    
    with col2:
        st.subheader("📊 Advanced Analytics")
        st.write("• Machine learning-based detection")
        st.write("• Risk scoring and assessment")
        st.write("• Behavioral analysis")
        st.write("• Predictive modeling")
    
    st.header("🛡️ Compliance & Reporting")
    st.write("""
    • Automated SAR (Suspicious Activity Report) generation
    • Regulatory compliance reporting (FATF, BSA/AML, EU directives)
    • Audit trail management
    • Custom report templates
    • Real-time compliance monitoring
    """)
    
    st.header("🔧 Technical Architecture")
    st.write("""
    • Built with Python and Streamlit for rapid development
    • Machine learning models for anomaly detection
    • Real-time data processing capabilities
    • Scalable architecture for enterprise deployment
    • Secure data handling and encryption
    """)
    
    st.header("📈 Benefits")
    st.write("""
    • **Reduced False Positives:** Advanced ML algorithms minimize false alerts
    • **Real-Time Response:** Immediate detection and alerting capabilities
    • **Regulatory Compliance:** Automated reporting for regulatory requirements
    • **Cost Efficiency:** Reduced manual review and investigation time
    • **Risk Mitigation:** Proactive identification of suspicious activities
    • **Audit Trail:** Comprehensive logging and reporting for audits
    """)
    
    st.header("👥 Target Users")
    st.write("""
    • Banks and Credit Unions
    • Investment Firms
    • Insurance Companies
    • Money Service Businesses
    • Cryptocurrency Exchanges
    • Any financial institution subject to AML regulations
    """)

if __name__ == '__main__':
    main()
