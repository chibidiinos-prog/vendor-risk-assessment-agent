from dotenv import load_dotenv
import os
# Load variables from .env 
load_dotenv() 
api_key = os.getenv("OPENAI_API_KEY") 
model_name = os.getenv("MODEL_NAME") 
print("API key starts with:", api_key[:5] if api_key else "NOT FOUND") 
print("Model name:", model_name)
