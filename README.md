README File
🛡️ Vendor Risk Assessment Agent
This is an AI powered vendor questionnaire analysis, risk scoring, and automated PDF reporting agent.
It is a modern, automated Vendor Risk Assessment tool built with Streamlit, LangChain, and OpenAI. 
# Operational procedure
Upload a vendor questionnaire → extract key facts → compute a risk score → download a polished PDF report.
Perfect for due diligence workflows, compliance teams, and AI powered automation demos.
✨ Features
   📄 Upload vendor questionnaires (PDF, DOCX, TXT, XLSX)
	🤖 AI driven fact extraction using a custom VendorAgent
	📊 Automated vendor risk scoring
	📝 Downloadable PDF risk assessment report
	⚡ Fast, clean, single page Streamlit UI
	🧩 Modular architecture for easy extension
===============================================================================
📦 Installation
Clone the repository:
git clone https://github.com/<your-username>/<your-repo>.git
cd <your-repo>
Install dependencies:
pip install -r requirements.txt

===========================================================================================
Set your environment variables:
OPENAI_API_KEY=your_api_key_here
▶️ Running the App
Launch the Streamlit interface:
streamlit run appui.py

The app will open automatically in your browser.
🧠 How It Works
1. Document Ingestion
document_ingester.py extracts text from PDFs, DOCX, TXT, and XLSX files.
2. AI Fact Extraction
VendorAgent analyzes the text and extracts structured facts such as:
	Vendor name
	Security controls
	Compliance frameworks
	Data handling practices
	Risk indicators
3. Risk Scoring
vendor_scoring.py evaluates extracted facts and generates a structured risk score.
4. PDF Report Generation
A final PDF summarizes:
	Extracted facts
	Risk score
	Recommendations
Users can download the report directly from the UI.

📂 Project Structure
project/
│
├── appui.py                     # Streamlit UI
├── vendor_agent.py              # AI agent for fact extraction
├── vendor_scoring.py            # Vendor risk scoring logic
├── document_ingester.py         # File loading & text extraction
├── agent.py                     # Optional research/summarization agent
│
├── requirements.txt             # Dependencies
└── README.md                    # Documentation

========================================================================================
🧰 Requirements
streamlit
python-dotenv
langchain
langchain-core
langchain-community
openai
tiktoken
PyPDF2
pdfminer.six
python-docx
pandas
numpy
fpdf
reportlab
requests

=====================================================================================================
🛠 Customization
You can easily extend the system:
•	Modify risk scoring logic → vendor_scoring.py
•	Adjust fact extraction prompts → vendor_agent.py
•	Add new document types → document_ingester.py
•	Change UI layout → appui.py
🤝 Contributing
Pull requests are welcome. For major changes, open an issue to discuss what you’d like to improve.
📄 License
This project is available for educational and professional development use. Feel free to adapt it for your own workflows.


"# vendor-risk-assessment-agent" 
