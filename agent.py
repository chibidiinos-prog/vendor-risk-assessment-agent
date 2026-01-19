# agent.py

import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from document_ingester import load_document

# Load environment variables
load_dotenv()

# Initialize the model
model = ChatOpenAI(
    model=os.getenv("MODEL_NAME"),
    api_key=os.getenv("OPENAI_API_KEY"),
    temperature=0.2
)

# Reusable prompt template
prompt = ChatPromptTemplate.from_messages([
    ("system",
     "You are a highly skilled research assistant. "
     "You help analyze academic topics, summarize papers, "
     "explain concepts clearly, and provide citations when appropriate."),
    ("user", "{question}")
])


def ask_research_agent(question: str) -> str:
    """Send a question to the research assistant agent."""
    chain = prompt | model
    response = chain.invoke({"question": question})
    return response.content


def summarize_document(file_path: str) -> str:
    """Load a document and summarize it using the research assistant model."""
    text = load_document(file_path)

    # Summaries for long documents
    chunks = text.split("\n\n")
    summaries = []

    for chunk in chunks:
        if chunk.strip():
            summary = ask_research_agent(
                f"Summarize the following text:\n\n{chunk}"
            )
            summaries.append(summary)

    # Combine chunk summaries
    final_summary = ask_research_agent(
        "Combine the following summaries into a single, coherent summary:\n\n"
        + "\n\n".join(summaries)
    )

    return final_summary


def save_summary_to_file(summary: str, output_path: str):
    """Save the summary to a text file."""
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(summary)

# agent.py

import json
import os
import tempfile
from langchain.tools import tool
from utils.vendor_risk_report import generate_vendor_risk_report


@tool("generate_vendor_risk_report", return_direct=True)
def generate_vendor_risk_report_tool(extracted_facts_json: str, vendor_risk_score_json: str) -> str:
    """
    Generate a vendor risk assessment PDF and return the local file path.
    """
    extracted_facts = json.loads(extracted_facts_json)
    vendor_risk_score = json.loads(vendor_risk_score_json)

    vendor_name = extracted_facts.get("vendor_name", "vendor").replace(" ", "_")
    pdf_path = os.path.join(tempfile.gettempdir(), f"{vendor_name}_Risk_Assessment.pdf")

    generate_vendor_risk_report(
        extracted_facts=extracted_facts,
        vendor_risk_score=vendor_risk_score,
        output_path=pdf_path
    )

    return pdf_path
