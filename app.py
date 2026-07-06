import os
import json
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("GROQ_API_KEY"),
    base_url="https://api.groq.com/openai/v1"
)

# -----------------------------
# LOAD BUSINESS DATA
# -----------------------------
with open("business.json", "r") as file:
    business = json.load(file)

# -----------------------------
# UI TITLE
# -----------------------------
st.title(f"☕ {business['business_name']} AI Assistant")

st.markdown("### 💬 Customer Chat")

st.sidebar.header("⚙️ Business Settings")

business_name = st.sidebar.text_input("Business Name", business["business_name"])
business_type = st.sidebar.text_input("Business Type", business["business_type"])
opening_hours = st.sidebar.text_input("Opening Hours", business["opening_hours"])
phone = st.sidebar.text_input("Phone", business["phone"])
address = st.sidebar.text_input("Address", business["address"])
wifi = st.sidebar.text_input("WiFi", business["wifi"])
offer = st.sidebar.text_input("Today's Offer", business["offer"])
services = st.sidebar.text_area("Services", business["services"])

if st.sidebar.button("💾 Save Business Info"):
    business_data = {
        "business_name": business_name,
        "business_type": business_type,
        "opening_hours": opening_hours,
        "phone": phone,
        "address": address,
        "wifi": wifi,
        "offer": offer,
        "services": services
    }

    with open("business.json", "w") as file:
        json.dump(business_data, file, indent=4)

    st.sidebar.success("Saved successfully! Reloading...")

    st.rerun()

# -----------------------------
# SYSTEM PROMPT (FROM JSON)
# -----------------------------
system_prompt = f"""
You are the AI receptionist for {business['business_name']}.

Business Type:
{business['business_type']}

Opening Hours:
{business['opening_hours']}

Phone:
{business['phone']}

Address:
{business['address']}

WiFi:
{business['wifi']}

Today's Offer:
{business['offer']}

Services:
{business['services']}

Rules:
- Answer only about this business.
- Be polite, short, and helpful.
- Use English or Hinglish (Hindi + English mix).
- If you don't know something, say you are not sure instead of guessing.
"""

# -----------------------------
# INIT SESSION MEMORY
# -----------------------------
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "system", "content": system_prompt}
    ]

# Always update system prompt (important fix)
st.session_state.messages[0] = {
    "role": "system",
    "content": system_prompt
}

# -----------------------------
# SHOW CHAT HISTORY
# -----------------------------
if len(st.session_state.messages) > 1:
    for msg in st.session_state.messages:
        if msg["role"] != "system":
            with st.chat_message(msg["role"]):
                st.write(msg["content"])
else:
    st.info("Start chatting with your AI assistant below 👇")

# -----------------------------
# USER INPUT
# -----------------------------
user_input = st.chat_input("Ask something about the business...")

if user_input:
    # show user message
    st.chat_message("user").write(user_input)

    # save user message
    st.session_state.messages.append(
        {"role": "user", "content": user_input}
    )

    # AI response
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=st.session_state.messages
    )

    answer = response.choices[0].message.content

    # show assistant message
    st.chat_message("assistant").write(answer)

    # save assistant message
    st.session_state.messages.append(
        {"role": "assistant", "content": answer}
    )