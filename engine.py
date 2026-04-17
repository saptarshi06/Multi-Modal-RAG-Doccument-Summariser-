import google.generativeai as genai
import fitz  # PyMuPDF
from docx import Document
import pandas as pd
from PIL import Image
import io

from credentials import API_KEY
# Configure API Key

genai.configure(api_key=API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

def setup_model(api_key):
    """Configures the Gemini API with the user-provided key."""
    genai.configure(api_key=api_key)
    # Using the 2026 standard free-tier model
    return genai.GenerativeModel('gemini-3-flash-preview')

def get_file_content(uploaded_file):
    """Detects file type and extracts content accordingly."""
    ext = uploaded_file.name.split(".")[-1].lower()
    
    try:
        if ext == "pdf":
            doc = fitz.open(stream=uploaded_file.read(), filetype="pdf")
            return "\n".join([page.get_text() for page in doc])
        
        elif ext in ["docx", "doc"]:
            doc = Document(uploaded_file)
            return "\n".join([para.text for para in doc.paragraphs])
        
        elif ext in ["xlsx", "xls"]:
            df = pd.read_excel(uploaded_file)
            # Markdown is easier for LLMs to read than raw CSV strings
            return df.to_markdown()
        
        elif ext in ["jpg", "jpeg", "png"]:
            return Image.open(uploaded_file)
            
    except Exception as e:
        return f"Error processing file: {str(e)}"
    return None

def generate_ai_response(content, user_prompt, is_summary=False):
    """Sends content to Gemini and returns the text response."""
    if is_summary:
        full_prompt = f"Summarize the following content professionally and concisely:\n\n{content}"
    else:
        full_prompt = f"Context from file: {content}\n\nUser Question: {user_prompt}"

    try:
        # Gemini handles images and text differently in the SDK
        if isinstance(content, Image.Image):
            response = model.generate_content([user_prompt if not is_summary else "Summarize this image", content])
        else:
            response = model.generate_content(full_prompt)
        
        return response.text
    except Exception as e:
        return f"AI Error: {str(e)}"