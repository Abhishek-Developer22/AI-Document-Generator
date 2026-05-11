import os
import nltk
from nltk.tokenize import word_tokenize
from groq import Groq
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Download necessary NLP data
nltk.download('punkt', quiet=True)

def generate_ai_content(prompt, doc_type):
    """Calls Groq API to generate content with smart length limits."""
    
    # Initialize the Groq client
    client = Groq(
        api_key=os.getenv("GROQ_API_KEY"),
    )
    
    # --- SMART LOGIC: Check the Document Type ---
    if doc_type in ["Resume", "Cover Letter", "Letter"]:
        # Instructions for SHORT, punchy documents
        full_prompt = (
            f"You are an expert career coach and writer. Write a highly professional, concise, and impactful {doc_type} "
            f"based on this topic: '{prompt}'. "
            f"This document MUST be concise and strictly adhere to industry standards (maximum 1 to 2 pages). "
            f"Structure it perfectly with clean headings, bullet points, and strong action verbs. "
            f"Do not include any conversational filler. Output only the formatted document using Markdown (** and #)."
        )
        token_limit = 1500 # Resumes don't need to use all 4500 tokens
        
    else:
        # Instructions for MASSIVE, detailed documents (Reports, Assignments, etc.)
        full_prompt = (
            f"You are an expert researcher and writer. Write an extremely comprehensive, exhaustive, and highly detailed {doc_type} "
            f"based on the topic: '{prompt}'. "
            f"This document must be as long and in-depth as possible (aim for a masterclass level of detail). "
            f"Structure the document with: "
            f"\n1. A comprehensive Executive Summary."
            f"\n2. An extensive Introduction."
            f"\n3. At least 5-7 distinct, deep-dive chapters or sections exploring different angles of the topic."
            f"\n4. Case studies, real-world examples, or theoretical applications."
            f"\n5. Data analysis, methodologies, or historical context where applicable."
            f"\n6. A highly detailed Conclusion and Future Outlook."
            f"\nDo not use conversational filler. Output only the professionally formatted document using Markdown (** and #)."
        )
        token_limit = 4500 # Push to the Groq free tier limit
    # --------------------------------------------
    
    # Make the API call to Groq using our dynamic variables
    chat_completion = client.chat.completions.create(
        messages=[
            {
                "role": "user",
                "content": full_prompt,
            }
        ],
        model="llama-3.1-8b-instant",
        max_tokens=token_limit, # Uses the limit we set above based on doc type
        temperature=0.7, 
    )
    
    # Return the generated text
    return chat_completion.choices[0].message.content

def extract_nlp_features(text):
    """Basic NLP to extract keywords from generated text."""
    tokens = word_tokenize(text)
    # Simple logic: extract words longer than 5 chars as 'keywords'
    keywords = list(set([word.lower() for word in tokens if len(word) > 5 and word.isalnum()]))
    return keywords[:5] # Return top 5