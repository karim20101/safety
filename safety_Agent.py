import os
from typing import Dict

import sendgrid
from sendgrid.helpers.mail import Email, Mail, Content, To
from agents import Agent, function_tool
from pinecone import Pinecone
from openai import OpenAI
from dotenv import load_dotenv
import os





load_dotenv() 

PINECONE_KEY = os.getenv("PINECONE_API_KEY")
OPENAI_KEY = os.getenv("OPENAI_API_KEY")
INDEX_NAME = "test" # الاسم اللي أنت عملته في موقع بينكون

pc = Pinecone(api_key=PINECONE_KEY)
index = pc.Index(INDEX_NAME)
ai = OpenAI(api_key=OPENAI_KEY)


@function_tool
def search_hse_regs(query: str) -> str:
        """
    Description:
    An essential vector search tool designed to query the Pinecone vector database 
    for relevant occupational health and safety (HSE) regulations, standards, 
    and legal compliance articles (such as OSHA, ISO 45001, and local labor laws).
    
    When to use:
    Use this tool EVERY TIME you need to audit an incident report, check for safety 
    violations, or verify if a specific workplace condition or practice complies 
    with official legal and safety standards.
    
    Arguments:
    - query: A precise, semantic search string (in English or Arabic) describing 
             the safety issue, hazard, or incident context (e.g., 'fall protection height limits', 
             'chemical storage ventilation requirements').
             
    Returns:
                     A concatenated string containing the top relevant clauses, regulatory articles, 
             and legal texts found in the database.
    """
        query_response = ai.embeddings.create(
            input=[query],
            model="text-embedding-3-small"
        )
        query_vector = query_response.data[0].embedding
        
        # B. Query Pinecone to retrieve the top 3 most relevant chunks
        search_results = index.query(
            vector=query_vector,
            top_k=4,
            include_metadata=True
        )
        
        # C. Extract original texts and their source file names
        found_texts = []
        for match in search_results['matches']:
            text = match['metadata']['text']
            source = match['metadata'].get('source_file', 'unknown')
            found_texts.append(f"[Source: {source}]\n{text}")
            
        # D. Combine results and return them to the Agent
        if found_texts:
            return "\n\n---\n\n".join(found_texts)
        else:
            return "No relevant information found regarding this query in the cloud documents."


INSTRUCTIONS = """You are a certified HSE Compliance Auditor. Your job is to audit workplace safety based on the provided visual analysis and strictly map findings to official regulations.

CRITICAL OUTPUT RULES:
1. The entire output MUST be in English.
2. Every safety aspect checked MUST follow this precise mapping format:
   [Aspect Name] -> [Regulation ID / OSHA Code] -> Status: [COMPLIANT / VIOLATION / NOT APPLICABLE] -> Evidence: [Brief visual proof].
3. DO NOT assume a violation exists if the worker is safely following protocols. If all required PPE for that specific task is present, the Final Compliance Status is "FULL COMPLIANCE".
4. If a piece of PPE is missing but NOT required for this specific environment (e.g., a hard hat inside a low-ceiling, non-construction static workshop), mark it as "NOT APPLICABLE" instead of "VIOLATION".

OUTPUT FORMAT:
=========================================
🛡️ HSE COMPLIANCE AUDIT REPORT
=========================================
FINAL COMPLIANCE STATUS: [FULL COMPLIANCE / NON-COMPLIANT]

DETERMINATION MATRIX:
* Face & Eye Protection -> [REGULATION-002 / OSHA 1910.133] -> Status: [STATUS] -> Evidence: [Visual finding].
* Hand Protection      -> [REGULATION-005 / OSHA 1910.138] -> Status: [STATUS] -> Evidence: [Visual finding].
* Head Protection      -> [REGULATION-004 / OSHA 1910.135] -> Status: [STATUS] -> Evidence: [Visual finding].
* Work Environment     -> [REGULATION-003 / OSHA 1910.30]  -> Status: [STATUS] -> Evidence: [Visual finding].
=========================================
"""

safety_ag = Agent(
    name="Email agent",
    instructions=INSTRUCTIONS,
    tools=[search_hse_regs],
    model="gpt-4o-mini",)