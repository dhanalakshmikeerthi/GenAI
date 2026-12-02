import streamlit as st

from agents import genserve_agent
from data import (
    generators,
    technicians,
    amc_records,
    service_tickets
)


st.set_page_config(
    page_title="GenServe AI",
    page_icon="⚡",
    layout="wide"
)


st.title("⚡ GenServe AI")

st.subheader(
    "AI-Powered Generator Service Management System"
)

st.write(
    "GenServe AI uses multiple AI agents to coordinate "
    "generator breakdowns, maintenance, AMC, technicians "
    "and inventory."
)


# --------------------------------------------------
# DASHBOARD
# --------------------------------------------------

st.markdown("## 📊 Service Dashboard")

col1, col2, col3, col4 = st.columns(4)

with col1:
    breakdown_count = sum(
        1
        for g in generators.values()
        if g["status"] == "Breakdown"
    )

    st.metric(
        "Active Breakdowns",
        breakdown_count
    )

with col2:
    st.metric(
        "Technicians Available",
        len([
            t for t in technicians
            if t["status"] == "Available"
        ])
    )

with col3:
    st.metric(
        "Expiring AMCs",
        sum(
            1
            for a in amc_records
            if a["status"] == "Expiring Soon"
        )
    )

with col4:
    st.metric(
        "Service Tickets",
        len(service_tickets)
    )


st.divider()


# --------------------------------------------------
# AI ASSISTANT
# --------------------------------------------------

st.markdown("## 🤖 AI Service Assistant")

user_message = st.text_area(
    "Enter your request",
    placeholder=(
        "Example: Our hospital generator DG-102 "
        "has stopped working. We need a technician urgently."
    ),
    height=120
)


if st.button(
    "🤖 Analyze Request",
    use_container_width=True
):

    if user_message.strip():

        with st.spinner(
            "GenServe AI agents are analyzing the request..."
        ):

            result = genserve_agent(user_message)


        st.success("Request processed successfully")


        # --------------------------------------------------
        # BREAKDOWN
        # --------------------------------------------------

        if result["category"] == "BREAKDOWN":

            st.markdown("## 🚨 Breakdown Alert")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric(
                    "Request Type",
                    "BREAKDOWN"
                )

            with col2:
                st.metric(
                    "Generator",
                    result["generator"]
                )

            with col3:
                st.metric(
                    "Priority",
                    "🔴 URGENT"
                )


            st.markdown("### 👤 Customer")

            st.info(result["customer"])


            st.markdown("### 🔧 Breakdown Analysis")

            st.write(result["breakdown"])


            st.markdown("### 👨‍🔧 Technician Assignment")

            st.write(result["technician"])


            ticket = result["ticket"]

            st.markdown("### 📋 Service Ticket")

            c1, c2 = st.columns(2)

            with c1:

                st.write(
                    f"**Ticket ID:** {ticket['ticket_id']}"
                )

                st.write(
                    f"**Generator:** {ticket['generator']}"
                )

                st.write(
                    f"**Customer:** {ticket['customer']}"
                )

            with c2:

                st.write(
                    f"**Priority:** 🔴 {ticket['priority']}"
                )

                st.write(
                    f"**Technician:** {ticket['technician']}"
                )

                st.write(
                    f"**Status:** 🟢 {ticket['status']}"
                )


            st.success(
                "Service ticket created and technician assigned."
            )


        # --------------------------------------------------
        # OTHER REQUESTS
        # --------------------------------------------------

        else:

            st.markdown(
                f"## 🤖 {result['category']} Agent Response"
            )

            st.write(result["result"])


    else:

        st.warning(
            "Please enter a service request."
        )


st.divider()


# --------------------------------------------------
# AGENT WORKFLOW
# --------------------------------------------------

st.markdown("## 🧠 GenServe AI Agent Workflow")

st.markdown(
"""
**User Request**

⬇️

🧠 **Supervisor Agent**

⬇️

🎯 **Intent Classification**

⬇️

🔧 **Specialized Agent**

⬇️

👨‍🔧 **Technician / Business Tool**

⬇️

📋 **Service Ticket**

⬇️

👤 **Business Action**
"""
)


# --------------------------------------------------
# SERVICE TICKETS
# --------------------------------------------------

st.markdown("## 📋 Service Tickets")

if service_tickets:

    for ticket in service_tickets:

        with st.expander(
            f"{ticket['ticket_id']} — "
            f"{ticket['generator']} — "
            f"{ticket['priority']}"
        ):

            st.write(
                f"**Customer:** {ticket['customer']}"
            )

            st.write(
                f"**Generator:** {ticket['generator']}"
            )

            st.write(
                f"**Issue:** {ticket['issue']}"
            )

            st.write(
                f"**Technician:** {ticket['technician']}"
            )

            st.write(
                f"**Status:** {ticket['status']}"
            )

else:

    st.info("No service tickets created yet.")
