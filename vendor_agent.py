# vendor_agent.py

import os
import json
from dotenv import load_dotenv
from typing import Dict, Any

from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from vendor_prompts import EXTRACTION_PROMPT, RISK_REGISTER_PROMPT, EXEC_SUMMARY_PROMPT
from document_ingester import load_document
from agent import ask_research_agent, generate_vendor_risk_report_tool
from vendor_scoring import compute_overall_risk, compute_domain_scores

#from langchain.agents import AgentExecutor, create_openai_functions_agent

# Load environment variables
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")


# ---------------------------------------------------------
# Vendor Fact Extraction
# ---------------------------------------------------------
class VendorAgent:
    def __init__(self, model_name="gpt-4o-mini"):
        self.llm = ChatOpenAI(model=model_name, temperature=0)
        self.prompt = PromptTemplate(
            template=EXTRACTION_PROMPT,
            input_variables=["document_text"]
        )

    def extract_facts(self, text: str) -> dict:
        chain = self.prompt | self.llm
        response = chain.invoke({"document_text": text})
        raw_output = response.content

        try:
            return json.loads(raw_output)
        except json.JSONDecodeError:
            return self._repair_json(raw_output)

    def _repair_json(self, text: str) -> dict:
        try:
            start = text.index("{")
            end = text.rindex("}") + 1
            return json.loads(text[start:end])
        except Exception:
            return {"error": "Could not parse JSON", "raw": text}


# ---------------------------------------------------------
# Helper: Load questionnaire
# ---------------------------------------------------------
def load_questionnaire(path: str) -> str:
    return load_document(path)


# ---------------------------------------------------------
# Alternative extraction
# ---------------------------------------------------------
def extract_vendor_facts(raw_text: str) -> Dict[str, Any]:
    prompt = f"""
You are a third-party risk analyst.

Extract structured JSON with:
- vendor_name
- handles_sensitive_data
- sensitive_data_types
- certifications
- security_controls (list of objects)

Text:
\"\"\"{raw_text}\"\"\"

Return ONLY valid JSON.
"""
    response = ask_research_agent(prompt)

    try:
        return json.loads(response)
    except Exception:
        return {"error": "Invalid JSON", "raw_output": response}


# ---------------------------------------------------------
# Risk Register + Executive Summary
# ---------------------------------------------------------
def generate_risk_register(structured_json: dict) -> list:
    prompt = RISK_REGISTER_PROMPT.format(data=json.dumps(structured_json))
    response = ask_research_agent(prompt)
    return json.loads(response)


def generate_executive_summary(structured_json: dict, overall_risk: str) -> str:
    prompt = EXEC_SUMMARY_PROMPT.format(
        data=json.dumps(structured_json),
        risk=overall_risk
    )
    return ask_research_agent(prompt)


# ---------------------------------------------------------
# Full Assessment Pipeline
# ---------------------------------------------------------
def assess_vendor_questionnaire(path: str):
    raw_text = load_questionnaire(path)
    facts = extract_vendor_facts(raw_text)

    domain_scores = compute_domain_scores(facts)
    overall_risk = compute_overall_risk(domain_scores)

    risk_register = generate_risk_register(facts)
    exec_summary = generate_executive_summary(facts, overall_risk)

    return {
        "facts": facts,
        "domain_scores": domain_scores,
        "overall_risk": overall_risk,
        "risk_register": risk_register,
        "executive_summary": exec_summary
    }


# ---------------------------------------------------------
# PDF Generation (LangChain 0.2+ compatible)
# ---------------------------------------------------------
from agent import generate_vendor_risk_report_tool
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage


def run_vendor_risk_report_agent(extracted_facts: dict, vendor_risk_score: dict) -> str:
    """
    Generate a vendor risk report PDF using LangChain 0.2+ tool calling.
    """

    llm = ChatOpenAI(model="gpt-4o-mini", temperature=0).bind_tools(
        [generate_vendor_risk_report_tool]
    )

    prompt = (
        "Generate the vendor risk assessment PDF using the provided structured data. "
        "Use the generate_vendor_risk_report tool.\n\n"
        f"EXTRACTED_FACTS_JSON: {json.dumps(extracted_facts)}\n"
        f"VENDOR_RISK_SCORE_JSON: {json.dumps(vendor_risk_score)}\n"
    )

    # Send a single message to the LLM
    #result = llm.invoke([HumanMessage(content=prompt)])

    # Extract tool call
    #tool_calls = result.additional_kwargs.get("tool_calls", [])

    #if not tool_calls:
        #raise ValueError("Tool was not called. Check prompt or tool registration.")

    # The tool returns the PDF path directly
    #return tool_calls[0]["args"]["return_value"]

# Send a single message to the LLM
    result = llm.invoke([HumanMessage(content=prompt)])

# Extract tool calls from the correct location
    tool_calls = result.tool_calls

    if not tool_calls:
        raise ValueError("Tool was not called. Check prompt or tool registration.")

# Extract arguments from the tool call
    args = tool_calls[0]["args"]

# Call the tool directly
    # Call the tool correctly
    pdf_path = generate_vendor_risk_report_tool.invoke({
    "extracted_facts_json": args["extracted_facts_json"],
    "vendor_risk_score_json": args["vendor_risk_score_json"]
    })
    return pdf_path

 

