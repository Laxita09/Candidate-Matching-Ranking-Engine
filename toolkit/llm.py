from dotenv import load_dotenv
import os
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

def llm_description(choice : str):
    """
    Initialize an LLM based on user choice (Google or Groq).
    """

    try:
        if choice.lower() == "google" :
            key = os.getenv("GOOGLE_API_KEY")
            if not key : 
                raise ValueError("Misssing Google API Key")
            return ChatGoogleGenerativeAI(model="gemini-1.5-flash-latest", google_api_key=key)
        
        elif choice.lower() == "groq" : 
            key = os.getenv("GROQ_API_KEY")
            if not key : 
                raise ValueError("Misssing Groq API Key")
            return ChatGroq(model="llama3-70b-8192", api_key=key)
        
        else:
            raise ValueError(f"Unsupported LLM choice : {choice}")
        
    except Exception as e:
        raise RuntimeError(f"failed to initialize the LLM : {e}")
   


