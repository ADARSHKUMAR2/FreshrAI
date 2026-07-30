import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_openrouter import ChatOpenRouter
from enum import StrEnum

# Load environment variables (API keys)
load_dotenv()

groq_llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.2,
    max_tokens=2500,
    api_key=os.getenv("GROQ_API_KEY"),
    max_retries=2,
    verbose=True,
)