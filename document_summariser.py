import streamlit as st
from engine import get_file_content, generate_ai_response, setup_model

st.set_page_config(page_title="File Summarizer", layout="centered")
st.title("Document Summarizer UI")

with st.sidebar:
    st.title("Settings")
    user_api_key = st.text_input("Enter Gemini API Key", type="password", help="Get one for free at aistudio.google.com")
    st.info("Your key is not stored. It is only used for the current session.")

# NEW: Create a place to store the model
if "model" not in st.session_state:
    st.session_state.model = None

# Logic to trigger setup_model
if user_api_key:
    try:
        # We only set it up if it hasn't been set up yet
        if st.session_state.model is None:
            st.session_state.model = setup_model(user_api_key)
    except Exception as e:
        st.error(f"Invalid API Key: {e}")

# --- Initialize Session State ---
if "messages" not in st.session_state:
    st.session_state.messages = []
if "extracted_data" not in st.session_state:
    st.session_state.extracted_data = None

# --- File Upload Section ---
uploaded_file = st.file_uploader(
    "Upload a file (Docs, Excel, PDF, or Images)", 
    type=["pdf", "docx", "xlsx", "jpg", "jpeg", "png"]
)

# --- Summarize Button ---
if st.button("Summarize"):
    if uploaded_file is not None:
        with st.spinner("Processing file and generating summary..."):
            # 1. Extract content using backend
            content = get_file_content(uploaded_file)
            st.session_state.extracted_data = content
            
            # 2. Get Summary from AI
            summary = generate_ai_response(st.session_state.model, content, "", is_summary=True)
            
            # 3. Save to chat history
            st.session_state.messages.append({"role": "assistant", "content": summary})
    else:
        st.warning("Please upload a file first.")

st.divider()

# --- Chat Interface ---
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

if prompt := st.chat_input("Ask a question about your file..."):
    if st.session_state.extracted_data is None:
        st.error("Please upload and summarize a file first so I have context!")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            # Get response using context stored in session state
            with st.spinner("Thinking..."):
                response = generate_ai_response(st.session_state.model, st.session_state.extracted_data, prompt)
                st.markdown(response)
            st.session_state.messages.append({"role": "assistant", "content": response})