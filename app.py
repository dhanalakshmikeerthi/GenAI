import streamlit as st

from agents import genserve_agent


st.set_page_config(
    page_title="GenServe AI",
    page_icon="⚡",
    layout="centered"
)


st.title("⚡ GenServe AI")

st.subheader(
    "AI-Powered Generator Service Management"
)

st.write(
    "Describe a generator service problem, "
    "maintenance request, AMC issue, technician "
    "requirement, or inventory request."
)


user_message = st.text_area(
    "Enter your request",
    placeholder=(
        "Example: ABC Hospital's DG-101 "
        "generator is not starting. "
        "They need urgent service."
    )
)


if st.button("🤖 Analyze Request"):

    if user_message.strip():

        with st.spinner("GenServe AI is analyzing..."):

            result = genserve_agent(user_message)

        st.success("Request processed")

        st.markdown("### AI Response")

        st.markdown("### 🤖 GenServe AI Response")
        
        st.markdown(result)

    else:

        st.warning("Please enter a request.")
