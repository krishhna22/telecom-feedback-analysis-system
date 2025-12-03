import streamlit as st
import pandas as pd
import os
from datetime import datetime
import plotly.express as px
import io

# ---------- CONFIG ----------
st.set_page_config(page_title="Telecom Feedback System", layout="wide")
DATA_FILE = "telecom_feedback_data.csv"
PDF_REPORT_PATH = "/mnt/data/pbl1.pdf"  # path to the uploaded report draft (for demo/reference)

# ---------- HELPERS ----------
def save_response(row: dict, file_path: str = DATA_FILE):
    df = pd.DataFrame([row])
    header = not os.path.exists(file_path)
    df.to_csv(file_path, mode="a", header=header, index=False)

def load_data(file_path: str = DATA_FILE):
    if os.path.exists(file_path):
        df = pd.read_csv(file_path, parse_dates=["Timestamp"], infer_datetime_format=True)
        return df
    else:
        return pd.DataFrame()

def download_buffer(df: pd.DataFrame):
    towrite = io.BytesIO()
    df.to_csv(towrite, index=False)
    towrite.seek(0)
    return towrite

# ---------- LAYOUT ----------
st.title("📡 Telecom Consumer Feedback & Research System")
st.markdown(
    "Collect consumer feedback on telecom services, show research context (TRAI/MNP), and visualize results. "
    "Use this demo for final practical — form + dashboard + research notes."
)
st.write("---")

tabs = st.tabs(["📝 Feedback Form", "📊 Dashboard", "📚 Research & References"])

# ---------------- TAB 1: Feedback Form ----------------
with tabs[0]:
    st.header("📝 Feedback Form (Please fill honestly)")
    st.markdown("**Instructions:** Fill the form and press *Submit Feedback*. Data will be stored and shown in Dashboard.")
    with st.form("feedback_form", clear_on_submit=True):
        st.subheader("👤 Respondent Profile")
        col1, col2, col3 = st.columns([1,1,1])
        with col1:
            age_group = st.selectbox("Age Group", ["Below 18", "18-25", "26-35", "36-45", "46+"])
        with col2:
            gender = st.selectbox("Gender", ["Male", "Female", "Other", "Prefer not to say"])
        with col3:
            city = st.text_input("City / State")
        st.subheader("📶 Service Quality Ratings (1 = Poor, 5 = Excellent)")
        col4, col5, col6 = st.columns(3)
        with col4:
            coverage = st.slider("Network Coverage", 1, 5, 3)
        with col5:
            internet_speed = st.slider("Internet/Data Speed", 1, 5, 3)
        with col6:
            call_quality = st.slider("Call Quality", 1, 5, 3)
        call_drop = st.selectbox("Call Drop Frequency", ["Never", "Rarely", "Sometimes", "Often"])

        st.subheader("📞 Customer Experience & Billing")
        billing_transparency = st.slider("Billing Transparency", 1, 5, 3)
        customer_support = st.slider("Customer Support Satisfaction", 1, 5, 3)

        st.subheader("💬 Connection Details")
        operator = st.selectbox("Telecom Operator", ["Jio", "Airtel", "VI", "BSNL", "Other"])
        connection_type = st.selectbox("Connection Type", ["Prepaid", "Postpaid"])

        st.subheader("🔎 Awareness & MNP (TRAI-related)")
        portability_awareness = st.radio("Are you aware of Mobile Number Portability (MNP)?", ["Yes", "No"])
        mnp_ported = st.radio("Have you ever ported your number?", ["Yes", "No", "Not Applicable"])
        # MNP follow-up if ported
        mnp_experience = ""
        if mnp_ported == "Yes":
            mnp_experience = st.text_input("If ported, briefly describe your experience (1-2 lines)")

        st.markdown("**Knowledge / Awareness Questions**")
        min_plan_awareness = st.radio("Do you know your operator's minimum recharge plan?", ["Yes", "No"])
        call_drop_regulation = st.radio("Are you aware that TRAI regulates call drop limits?", ["Yes", "No"])
        spam_complaint_awareness = st.radio("Do you know how to complain about spam calls/SMS (DND/TRAI)?", ["Yes", "No"])
        upc_knowledge = st.radio("Do you know how to generate UPC code for porting?", ["Yes", "No"])

        st.subheader("⚠️ Main Issue & Final Feedback")
        issue = st.selectbox("Biggest Issue You Face", ["Network issues", "Internet speed", "Billing issues", "Customer service", "SIM activation delay", "Spam calls/SMS", "Other"])
        other_issue = ""
        if issue == "Other":
            other_issue = st.text_input("Please specify other issue")

        recommend = st.radio("Would you recommend your current telecom operator?", ["Yes", "No"])
        comments = st.text_area("Additional Comments (Optional)")

        submitted = st.form_submit_button("Submit Feedback")

    if submitted:
        row = {
            "Age Group": age_group,
            "Gender": gender,
            "City": city,
            "Operator": operator,
            "Connection Type": connection_type,
            "Coverage": coverage,
            "Internet Speed": internet_speed,
            "Call Quality": call_quality,
            "Call Drop Frequency": call_drop,
            "Billing Transparency": billing_transparency,
            "Customer Support": customer_support,
            "MNP Awareness": portability_awareness,
            "Ported Before": mnp_ported,
            "MNP Experience": mnp_experience,
            "Min Plan Awareness": min_plan_awareness,
            "Call Drop Regulation Awareness": call_drop_regulation,
            "Spam Complaint Awareness": spam_complaint_awareness,
            "UPC Knowledge": upc_knowledge,
            "Issue": issue,
            "Other Issue": other_issue,
            "Recommend": recommend,
            "Comments": comments,
            "Timestamp": datetime.now().isoformat()
        }
        save_response(row)
        st.success("✅ Thank you — your feedback has been recorded.")
        st.balloons()
        st.rerun()


# ---------------- TAB 2: Dashboard ----------------
with tabs[1]:
    st.header("📊 Dashboard & Data Analysis")
    df = load_data()

    if df.empty:
        st.info("No responses yet. Submit a sample response in the 'Feedback Form' tab to view dashboard charts.")
    else:
        st.subheader("Raw Responses (most recent first)")
        st.dataframe(df.sort_values("Timestamp", ascending=False).reset_index(drop=True))

        st.markdown("### 🔎 Quick Metrics")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Responses", len(df))
        c2.metric("Unique Cities", df["City"].nunique())
        c3.metric("Operators (unique)", df["Operator"].nunique())
        df["Overall Rating"] = df[["Coverage", "Internet Speed", "Call Quality"]].mean(axis=1)
        c4.metric("Avg Overall Rating (1-5)", f"{df['Overall Rating'].mean():.2f}")

        st.markdown("---")

        # Operator distribution pie
        st.subheader("Operator Distribution")
        op_counts = df["Operator"].value_counts().reset_index()
        op_counts.columns = ["Operator", "Count"]
        fig_op = px.pie(op_counts, names="Operator", values="Count", title="Responses by Operator")
        st.plotly_chart(fig_op, use_container_width=True)

        # Average metrics per operator
        st.subheader("Average Ratings by Operator")
        avg_by_op = df.groupby("Operator")[["Coverage", "Internet Speed", "Call Quality", "Billing Transparency", "Customer Support"]].mean().reset_index()
        avg_melt = avg_by_op.melt(id_vars="Operator", var_name="Metric", value_name="Average")
        fig_avg = px.bar(avg_melt, x="Operator", y="Average", color="Metric", barmode="group", title="Average Scores by Operator")
        st.plotly_chart(fig_avg, use_container_width=True)

        # Issues
        st.subheader("Most Reported Issues")
        issues_count = df["Issue"].fillna("Not specified").value_counts().reset_index()
        issues_count.columns = ["Issue", "Count"]
        fig_issues = px.bar(issues_count, x="Issue", y="Count", title="Top Issues Reported")
        st.plotly_chart(fig_issues, use_container_width=True)

        # Awareness summary
        st.subheader("Awareness Summary (TRAI / MNP / UPC etc.)")
        aware_cols = ["Min Plan Awareness", "Call Drop Regulation Awareness", "Spam Complaint Awareness", "UPC Knowledge"]
        for col in aware_cols:
            if col in df.columns:
                st.write(f"**{col}:**")
                st.dataframe(df[col].value_counts().rename_axis(col).reset_index(name='Count'))

        st.markdown("---")
        st.subheader("Download collected data")
        buff = download_buffer(df)
        st.download_button("Download CSV", data=buff, file_name="telecom_feedback_data.csv", mime="text/csv")

        st.markdown("---")
        st.subheader("Auto Summary")
        top_issue = issues_count.iloc[0]["Issue"] if not issues_count.empty else "N/A"
        avg_rating = df["Overall Rating"].mean() if "Overall Rating" in df.columns else 0
        st.info(f"Total responses: {len(df)}. Most reported issue: {top_issue}. Average overall rating: {avg_rating:.2f}/5")

# ---------------- TAB 3: Research & References ----------------
with tabs[2]:
    st.header("📚 Research: Telecom Issues, TRAI Rules & MNP (Summary)")
    st.markdown("**Why research before survey?** A good questionnaire targets real problems — so we studied common telecom issues and TRAI/MNP rules before designing the form.")
    st.markdown("### Common Telecom Issues (India)")
    st.markdown(
        "- Call drops\n- Poor network coverage (especially indoors)\n- Slow internet/data speeds\n- Billing discrepancies & hidden charges\n- Poor customer support\n- SIM activation / porting delays\n- Spam calls & SMS\n- Confusing recharge plans"
    )
    st.markdown("### Key TRAI Points & User Rights")
    st.markdown(
        "- Operators must publish clear tariff plans and not charge hidden fees.\n"
        "- Quality of Service (QoS) rules exist (e.g., call drop monitoring).\n"
        "- Users can file complaints via TRAI and DoT portals.\n"
    )
    st.markdown("### MNP (Mobile Number Portability) - Quick Facts")
    st.markdown(
        "- Users can port their number between operators.\n"
        "- Typical porting time: ~3-5 days.\n"
        "- UPC (Unique Porting Code) validity: ~4 days (confirm with operator/TRAI updates).\n"
        "- Porting requires follow-up steps and may cause temporary service disruption."
    )
    st.markdown("### Sources / References")
    st.markdown(
        "- TRAI official website / guidelines (refer in report)\n"
        "- Telecom consumer complaint portals\n"
        "- Industry news & articles"
    )

    st.markdown("---")
    st.subheader("Reference / Draft Report (local file)")
    st.markdown("You can open the report draft saved locally on the demo machine:")
    st.write(f"PDF path (local): `{PDF_REPORT_PATH}`")
    if os.path.exists(PDF_REPORT_PATH):
        try:
            with open(PDF_REPORT_PATH, "rb") as f:
                pdf_bytes = f.read()
            st.download_button("Download Report PDF (local)", data=pdf_bytes, file_name="pbl1.pdf", mime="application/pdf")
        except Exception as e:
            st.warning("Report file exists but could not be loaded for download in this environment.")
    else:
        st.info("Report file not found at the path. (For demo, ensure file is placed at the indicated path.)")

st.write("---")
st.caption("Prototype built by team — Streamlit app collects survey data, stores to CSV, and provides dashboard analysis. Next: increase sample size and add advanced analytics if required.")
