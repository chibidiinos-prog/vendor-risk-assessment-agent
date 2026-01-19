EXTRACTION_PROMPT = """
You are a third‑party risk analyst.

Extract structured vendor risk information from the following questionnaire text.
Return ONLY valid JSON with this structure:

{{
  "vendor_name": "",
  "handles_sensitive_data": false,
  "sensitive_data_types": [],
  "certifications": [],
  "security_controls": [
      {{
        "control_id": "",
        "description": "",
        "present": "",
        "section": ""
      }}
  ],
  "notes": ""
}}

Text:
\"\"\"{document_text}\"\"\"

Return ONLY the JSON. No explanations.
"""


RISK_REGISTER_PROMPT = """
You are a risk analyst. Convert the following structured vendor data into
a list of risk register entries.

Input JSON:
{data}

Return a JSON list of objects with:
- risk_id
- description
- likelihood
- impact
- mitigation
"""



EXEC_SUMMARY_PROMPT = """
Write an executive summary for a vendor risk assessment.
Vendor Data:
{data}
Overall Risk Level: {risk}

Write a concise, professional summary.
"""
