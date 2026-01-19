# appui.py

import streamlit as st
from dotenv import load_dotenv
import os
import json

from agent import ask_research_agent, summarize_document
from vendor_agent import VendorAgent, run_vendor_risk_report_agent
from vendor_scoring import score_vendor
from document_ingester import load_document

load_dotenv()

st.set_page_config(page_title="Vendor Risk Assessment Agent", layout="wide")

st.title("🛡️ Vendor Risk Assessment Agent")

uploaded_file = st.file_uploader(
        "Upload vendor questionnaire",
        type=["pdf", "docx", "txt", "xlsx"]
    )

if uploaded_file:
        text = load_document(uploaded_file)

        agent = VendorAgent()
        facts = agent.extract_facts(text)

        st.subheader("Extracted Facts")
        st.json(facts)

        results = score_vendor(facts)

        st.subheader("Vendor Risk Score")
        st.json(results)

        if st.button("Generate PDF Report"):
            with st.spinner("Generating PDF via AI agent..."):
                pdf_path = run_vendor_risk_report_agent(facts, results)

            st.success("PDF report generated!")

            with open(pdf_path, "rb") as f:
                st.download_button(
                    label="Download Vendor Risk Assessment PDF",
                    data=f,
                    file_name=f"{facts.get('vendor_name','vendor').replace(' ', '_')}_Risk_Assessment.pdf",
                    mime="application/pdf"
                )

