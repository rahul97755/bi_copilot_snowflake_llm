import os
from dotenv import load_dotenv
from euriai.langchain import create_chat_model

# 🔑 Load env BEFORE reading variables
load_dotenv()

API_KEY = os.getenv("EURIAI_API_KEY")

if not API_KEY:
    raise RuntimeError(
        "EURIAI_API_KEY is not set. Please check your .env file."
    )

llm = create_chat_model(
    api_key=API_KEY
)
