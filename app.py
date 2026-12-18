import streamlit as st

from database import initialize_database
from agent import ask_agent


# Initialize database
initialize_database()

# Page configuration
st.set_page_config(
    page_title="CampusIQ - Student Assistant",
    page_icon="🎓",
    layout="centered"
)

st.title("🎓 CampusIQ")
st.subheader("Your Intelligent Student Assistant")

st.write(
    "Ask me about courses, eligibility "
    "or student support."
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent_history" not in st.session_state:
    st.session_state.agent_history = []

# Sidebar
with st.sidebar:

    st.header("Student Assistant")

    st.write("Available Services")

    st.write("📚 Course Search")
    st.write("✅ Eligibility Check")
    st.write("🎫 Support Ticket")

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.session_state.agent_history = []
        st.rerun()


# Display previous messages
for message in st.session_state.messages:

    with st.chat_message(message["role"]):
        st.markdown(message["content"])


# Chat input
question = st.chat_input(
    "Ask your question here..."
)

if question:

    # Display user question
    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    # Generate AI response
    with st.chat_message("assistant"):

        with st.spinner("CampusIQ is thinking..."):

            try:

                answer, history = ask_agent(
                    question,
                    st.session_state.agent_history.copy()
                )

                if not isinstance(answer, str):
                    answer = str(answer)

                st.markdown(answer)

                # Save conversation history
                st.session_state.agent_history = history

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer
                })

            except Exception as e:

                st.error(
                    f"Something went wrong: {str(e)}"
                )
