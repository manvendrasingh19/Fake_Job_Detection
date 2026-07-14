import streamlit as st
from utils.insights import get_insights
from utils.pdf_generator import generate_report
from utils.sample_data import GENUINE_JOB, FAKE_JOB
from datetime import datetime
st.set_page_config(
    page_title="Prediction",
    layout="wide"
)

st.title("🔍 Fake Job Prediction")

st.write(
    "Fill in the job information below to determine whether the posting is genuine or fraudulent."
)

st.divider()

if "sample" not in st.session_state:
    st.session_state.sample = {
        "title": "",
        "company": "",
        "description": "",
        "requirements": "",
        "benefits": ""
    }
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🟢 Load Genuine Example"):
        st.session_state.sample = GENUINE_JOB

with col2:
    if st.button("🔴 Load Fraudulent Example"):
        st.session_state.sample = FAKE_JOB
with col3:
    if st.button("🗑️ Clear Form"):
        st.session_state.sample = {
            "title": "",
            "company": "",
            "description": "",
            "requirements": "",
            "benefits": ""
        }
        st.rerun()

with st.form("prediction_form"):

    title = st.text_input(
        "Job Title",
        value=st.session_state.sample["title"]
    )

    company = st.text_area(
        "Company Profile",
        value=st.session_state.sample["company"]
    )

    description = st.text_area(
        "Job Description",
        height=220,
        value=st.session_state.sample["description"]
    )

    requirements = st.text_area(
        "Requirements",
        value=st.session_state.sample["requirements"]
    )

    benefits = st.text_area(
        "Benefits",
        value=st.session_state.sample["benefits"]
    )

    submitted = st.form_submit_button("Predict")



if submitted:

    from utils.preprocessing import clean_text
    from utils.model_loader import model, vectorizer
    # st.write(type(model))

    # Validation
    if not title.strip():
        st.error("Please enter the Job Title.")
        st.stop()

    if not description.strip():
        st.error("Please enter the Job Description.")
        st.stop()

    combined = " ".join([
        title,
        company,
        description,
        requirements,
        benefits
    ]).strip()

    if not combined:
        st.warning("Please enter job information.")
        st.stop()

    # Preprocess
    cleaned = clean_text(combined)

    # Vectorize
    vector = vectorizer.transform([cleaned])

    # Predict
    import time

    with st.spinner("🔍 Analyzing Job Posting..."):
        time.sleep(2)
        prediction = model.predict(vector)[0]
    probabilities = model.predict_proba(vector)[0]
    confidence = probabilities.max() * 100
    positive, warnings, recommendation = get_insights(
    combined,
    prediction
    )
    
    fake_probability = probabilities[1] * 100
    real_probability = probabilities[0] * 100

    # Show Positive Indicators
    st.subheader("✅ Positive Indicators")
    if positive:
        for item in positive:
            st.success(item)
    else:
        st.info("No strong positive indicators detected.")

    # Show Warning Signs
    st.subheader("⚠ Warning Signs")
    if warnings:
        for item in warnings:
            st.warning(item)
    else:
        st.success("No suspicious keywords detected.")

    # Show Recommendation
    st.subheader("💡 Recommendation")
    st.info(recommendation)



    st.divider()

    col1, col2 = st.columns([2, 1])

    with col1:

        if prediction == 0:
            st.success("✅ Genuine Job Posting")
        else:
            st.error("🚨 Fraudulent Job Posting")

    with col2:
        st.metric(
            "Confidence",
            f"{confidence:.2f}%"
        )

    st.subheader("Prediction Probability")

    st.progress(fake_probability / 100)

    col1, col2 = st.columns(2)

    col1.metric(
        "Real Job",
        f"{real_probability:.2f}%"
    )

    col2.metric(
        "Fake Job",
        f"{fake_probability:.2f}%"
    )

    now = datetime.now()
    current_time = now.strftime("%d-%m-%Y %H:%M")
    report_file = "prediction_report.pdf"
    generate_report(
        report_file,
        title,
        "Genuine Job Posting" if prediction == 0 else "Fraudulent Job Posting",
        confidence,
        real_probability,
        fake_probability,
        positive,
        warnings,
        recommendation
    )
    with open(report_file, "rb") as file:
        st.download_button(
            label="📄 Download Prediction Report",
            data=file,
            file_name="prediction_report.pdf",
            mime="application/pdf"
        )





st.sidebar.success("🟢 Model Loaded")

st.sidebar.info("Version 1.0")

st.sidebar.caption("© 2026 Anjali Pandey")