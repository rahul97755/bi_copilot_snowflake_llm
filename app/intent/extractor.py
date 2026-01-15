import json
import re 
from typing import Optional, Dict

from app.llm.euriai_client import llm
from app.llm.intent_prompt import INTENT_PROMPT
from app.intent.normalizer import normalize_intent, normalize_filters


def safe_json_parse(text):
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        return json.loads(match.group())
    except json.JSONDecodeError:
        return None

def extract_intent(question): 
    """
        Processes a natural language question to extract structured intent.
        This function coordinates with an LLM to transform raw text into a 
        standardized dictionary format containing metrics, groupings, and filters.
       Args:
            question (str): The user's natural language input.
        Returns:
            dict: A normalized intent object, or None if parsing fails.
        """
    # #1. --> What this does Sends the prompt + user question to the LLM (EuriAI / LangChain model) The LLM is instructed to return JSON intent only#  
    
    raw = llm.invoke(INTENT_PROMPT + question).content 
    
    #2. -->safe_json_parse(raw) Standardizes the intent structure Safely converts LLM text → Python dict#

    parsed = safe_json_parse(raw) 

    # 3. --> Standardizes the intent structure fixs missing keys , wrong datatype , inconsistant formats etc 
    intent = normalize_intent(parsed)
   
    # 4. --> if LLM reponse out of scope or not persable or logically invalid  stop execution early 
    if intent is None:
        return None
    
    #5. --> Ensuring metrix always exist 
    intent.setdefault("metrics", [])
    
    #
    intent.setdefault("group_by", [])

    #6. --> Converts messy filters into a single, clean dict  
    
    intent["filters"] = normalize_filters(intent.get("filters", {}))

    return intent