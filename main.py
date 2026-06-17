import streamlit as st
import PyPDF2
import io
from openai import OpenAI


# Page setup
st.set_page_config(
    page_title="AI Resume Critiquer",
    page_icon="📃",
    layout="centered"
)

st.title("AI Resume Critiquer")
st.markdown(
    "Upload your resume and get AI-powered feedback tailored to your needs!"
)


# LM Studio connection
client = OpenAI(
    base_url="http://localhost:1234/v1",
    api_key="lm-studio"
)


# Upload section
uploaded_file = st.file_uploader(
    "Upload your resume (PDF or TXT)",
    type=["pdf", "txt"]
)

job_role = st.text_input(
    "Enter the job role you're targeting (optional)"
)

analyze = st.button("Analyze Resume")


# Extract PDF text
def extract_text_from_pdf(pdf_file):

    pdf_reader = PyPDF2.PdfReader(pdf_file)

    text = ""

    for page in pdf_reader.pages:

        extracted = page.extract_text()

        if extracted:
            text += extracted + "\n"

    return text


# Extract uploaded file text
def extract_text_from_file(uploaded_file):

    if uploaded_file.type == "application/pdf":

        return extract_text_from_pdf(
            io.BytesIO(uploaded_file.read())
        )

    return uploaded_file.read().decode("utf-8")


# Main logic
if analyze:

    if not uploaded_file:

        st.warning("Please upload a resume file.")

    else:

        try:

            st.write("Reading resume...")

            file_content = extract_text_from_file(
                uploaded_file
            )

            if not file_content.strip():

                st.error(
                    "File does not contain readable text."
                )

                st.stop()

            # Prevent huge prompts
            file_content = file_content[:4000]

            prompt = f"""
Please analyze this resume.

Give feedback on:

1. Resume clarity
2. Skills presentation
3. Experience quality
4. Resume strengths
5. Improvements for:
{job_role if job_role else "general job applications"}

Resume:

{file_content}

Return structured feedback.
"""

            st.write(
                "Sending request to LM Studio..."
            )

            with st.spinner(
                "Analyzing resume..."
            ):

                response = (
                    client.chat.completions.create(
                        model="qwen2.5-7b-instruct",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "You are an expert HR "
                                    "and resume reviewer."
                                )
                            },
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ],
                        temperature=0.5,
                        max_tokens=500,
                        timeout=60
                    )
                )

            st.success(
                "Analysis complete!"
            )

            st.markdown(
                "## Analysis Results"
            )

            st.markdown(
                response.choices[0]
                .message.content
            )

        except Exception as e:

            st.error(
                f"Error: {str(e)}"
            )