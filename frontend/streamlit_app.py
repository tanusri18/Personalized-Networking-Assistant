import os
from datetime import datetime

import requests
import streamlit as st

API_BASE = os.getenv("API_BASE", "http://localhost:8000/api")


def fetch_history():
    try:
        response = requests.get(f"{API_BASE}/history", timeout=10)
        response.raise_for_status()
        return response.json().get("history", [])
    except requests.RequestException as exc:
        st.error(f"Unable to fetch history: {exc}")
        return []


def fetch_factcheck(query: str):
    try:
        response = requests.get(f"{API_BASE}/factcheck", params={"query": query}, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Unable to fetch fact check: {exc}")
        return None


def create_starters(description: str, interests: str, num_starters: int):
    payload = {
        "description": description,
        "interests": [item.strip() for item in interests.split(",") if item.strip()],
        "num_starters": num_starters,
    }
    try:
        response = requests.post(f"{API_BASE}/generate", json=payload, timeout=30)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        st.error(f"Unable to generate starters: {exc}")
        return None


def send_feedback(entry_id: int, feedback: str):
    payload = {"entry_id": entry_id, "feedback": feedback}
    try:
        response = requests.post(f"{API_BASE}/feedback", json=payload, timeout=10)
        response.raise_for_status()
        st.success("Feedback recorded.")
    except requests.RequestException as exc:
        st.error(f"Unable to submit feedback: {exc}")


st.set_page_config(
    page_title="Networking Assistant",
    page_icon="🤝",
    layout="wide",
)

st.title("Personalized Networking Assistant")
st.markdown(
    "Use AI-powered prompts to prepare for event conversations, verify facts quickly, and review your history."
)

tabs = st.tabs(["Generate Starters", "Quick Fact Verification", "History", "Settings"])

with tabs[0]:
    st.header("Generate Smart Conversation Starters")
    description = st.text_area("Event description", value="AI for Sustainable Cities", height=120)
    interests = st.text_input("Interests (comma-separated)", value="climate change, urban planning")
    num_starters = st.slider("Number of suggestions", min_value=1, max_value=5, value=3)

    if st.button("Create Starters"):
        if not description.strip():
            st.warning("Please enter an event description.")
        else:
            result = create_starters(description, interests, num_starters)
            if result:
                st.success("Generated conversation starters successfully.")
                st.subheader("Extracted Themes")
                st.write(result.get("themes", []))
                st.subheader("Suggestions")
                for index, suggestion in enumerate(result.get("suggestions", []), start=1):
                    st.markdown(f"**{index}.** {suggestion}")
                st.session_state["last_entry_id"] = result.get("history_entry", {}).get("id")
                st.session_state["last_suggestions"] = result.get("suggestions", [])

    if "last_suggestions" in st.session_state:
        st.divider()
        st.subheader("Review Generated Suggestions")
        selected = st.selectbox("Select a suggestion to rate", st.session_state["last_suggestions"])
        feedback_choice = st.radio("Feedback", ["up", "down"], horizontal=True)
        if st.button("Submit Feedback"):
            if "last_entry_id" in st.session_state:
                send_feedback(st.session_state["last_entry_id"], feedback_choice)
            else:
                st.warning("Generate suggestions first before submitting feedback.")

with tabs[1]:
    st.header("Quick Fact Verification")
    query = st.text_input("Search Wikipedia for a brief summary", value="blockchain in healthcare")
    if st.button("Verify Fact"):
        if not query.strip():
            st.warning("Please enter a fact or topic to verify.")
        else:
            result = fetch_factcheck(query)
            if result:
                st.subheader(result.get("title", "Result"))
                st.write(result.get("summary", "No summary returned."))
                source = result.get("source_url")
                if source:
                    st.markdown(f"[Source]({source})")

with tabs[2]:
    st.header("Conversation History")
    history = fetch_history()
    if not history:
        st.info("No history records yet. Generate a suggestion to start tracking your networking practice.")
    else:
        for entry in sorted(history, key=lambda item: item["created_at"], reverse=True):
            created_at = datetime.fromisoformat(entry["created_at"].replace("Z", ""))
            st.markdown(f"**{created_at.strftime('%Y-%m-%d %H:%M:%S')}**")
            st.write(f"**Event:** {entry['description']}")
            st.write(f"**Interests:** {', '.join(entry['interests'])}")
            st.write("**Suggestions:**")
            for suggestion in entry["suggestions"]:
                st.markdown(f"- {suggestion}")
            if entry.get("feedback"):
                st.write(f"**Feedback:** {entry['feedback']}")
            st.divider()

with tabs[3]:
    st.header("Settings & Notes")
    st.markdown(
        "- Start the backend with `uvicorn backend.app:app --reload --port 8000`\n"
        "- Then run the Streamlit frontend with `streamlit run frontend/streamlit_app.py`\n"
        "- If your backend runs on a different host, set `API_BASE` before launching Streamlit." 
    )
    st.text_area("Backend base URL", value=API_BASE, height=50)
    st.markdown(
        "This app uses DistilBERT for theme extraction, GPT-2 for prompt generation, and Wikipedia API for quick fact verification."
    )
