
import streamlit as st
from google import genai
from google.genai import types

client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])


st.title("My AI Tool")
user_text = st.text_area("Enter your topic or text:")

if st.button("Generate") and user_text.strip():
    with st.spinner("Working..."):
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=user_text,
            config=types.GenerateContentConfig(
                system_instruction="Give clear, short, practical output."
            ),
        )
    st.write(response.text)
