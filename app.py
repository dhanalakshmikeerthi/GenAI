import streamlit as st
from agents import genserve_agent


st.set_page_config(
    page_title="GenServe AI",
    page_icon="⚡"
)

st.title("⚡ GenServe AI")

st.write(
    "AI-powered generator service management assistant"
)

user_message = st.text_area(
    "Enter your service request",
    placeholder=(
        "Example: Our hospital generator DG-102 "
        "has stopped working. We need a technician urgently."
    ),
    height=130
)

if st.button("🤖 Analyze Request"):
    if user_message.strip():

        with st.spinner("Analyzing request..."):
            result = genserve_agent(user_message)

        st.success("Request analyzed")

        st.markdown("### 🤖 GenServe AI Response")

        # Display each response line separately
        for line in result.split("\n"):
            if line.strip():
                st.write(line)

    else:
        st.warning("Please enter a service request.")
    
