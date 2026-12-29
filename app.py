
import streamlit as st
from google import genai
import database
from datetime import datetime, timezone, timedelta
from dotenv import load_dotenv
from rag.pdf_reader import extract_text_from_pdf
from rag.retriever import retrieve_relevant_chunks

load_dotenv()

st.set_page_config(
    page_title="My AI Chatbot",
    page_icon="🤖",
    layout="wide"
)

MODEL = "gemini-3.5-flash-lite"

IST = timezone(timedelta(hours=5, minutes=30))


# Convert database UTC time to IST
def format_timestamp(timestamp):

    utc_time = datetime.strptime(
        timestamp,
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)

    return utc_time.astimezone(IST).strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


# Get current IST time
def current_ist_time():

    return datetime.now(IST).strftime(
        "%d-%m-%Y %I:%M:%S %p"
    )


# Categorize chats by date
def get_date_category(created_at):

    utc_time = datetime.strptime(
        created_at,
        "%Y-%m-%d %H:%M:%S"
    ).replace(tzinfo=timezone.utc)

    chat_date = utc_time.astimezone(IST).date()
    today = datetime.now(IST).date()

    if chat_date == today:
        return "Today"

    elif chat_date == today - timedelta(days=1):
        return "Yesterday"

    else:
        return "Older"


@st.cache_resource
def get_client():
    return genai.Client()


client = get_client()
database.create_tables()


# Initialize PDF uploader version
if "pdf_uploader_version" not in st.session_state:
    st.session_state.pdf_uploader_version = 0


# Remove PDF completely
def remove_pdf():

    st.session_state.pop("document_pages", None)
    st.session_state.pop("document_name", None)

    # Change widget key to reset file uploader
    st.session_state.pdf_uploader_version += 1


# Create new conversation
def start_new_chat():

    conversation_id = database.create_conversation()

    st.session_state.active_chat = conversation_id
    st.session_state.chat = client.chats.create(
        model=MODEL
    )


# Load existing conversation
def load_chat(conversation_id):

    messages = database.get_messages(conversation_id)

    history = [
        {
            "role": "user" if role == "user" else "model",
            "parts": [{"text": content}]
        }
        for role, content, created_at in messages
    ]

    st.session_state.chat = client.chats.create(
        model=MODEL,
        history=history
    )

    st.session_state.active_chat = conversation_id


# Initialize active chat
if "active_chat" not in st.session_state:
    start_new_chat()


# SIDEBAR
with st.sidebar:

    st.title("🤖 My AI Chatbot")

    st.divider()

    st.subheader("📄 Chat with PDF")

    uploaded_pdf = st.file_uploader(
        "Upload your PDF",
        type=["pdf"],
        key=f"pdf_uploader_{st.session_state.pdf_uploader_version}"
    )

    if uploaded_pdf is not None:

        if st.button("📖 Process PDF", use_container_width=True):

            try:
                with st.spinner("Reading PDF..."):

                    pages = extract_text_from_pdf(uploaded_pdf)

                    if not any(p["text"].strip() for p in pages):
                        st.error("No readable text found in this PDF.")

                    else:
                        st.session_state.document_pages = pages
                        st.session_state.document_name = uploaded_pdf.name

                        st.success(
                            f"Successfully processed {len(pages)} pages!"
                        )

            except Exception as e:
                st.error(f"PDF processing failed: {e}")

    if st.session_state.get("document_pages"):

        st.success(
            f"📄 Loaded: {st.session_state.document_name}"
        )

        st.button(
            "❌ Remove PDF",
            use_container_width=True,
            on_click=remove_pdf
        )

    # New chat
    if st.button("➕ New Chat", use_container_width=True):

        start_new_chat()
        st.rerun()

    # Delete all chats
    if st.button("🗑️ Delete All Chats", use_container_width=True):

        st.session_state.confirm_delete_all = True

    if st.session_state.get("confirm_delete_all", False):

        st.warning(
            "Are you sure you want to delete all conversations?"
        )

        col1, col2 = st.columns(2)

        with col1:

            if st.button("Yes, Delete", use_container_width=True):

                database.delete_all_conversations()

                st.session_state.active_chat = None
                st.session_state.chat = None
                st.session_state.confirm_delete_all = False

                st.rerun()

        with col2:

            if st.button("Cancel", use_container_width=True):

                st.session_state.confirm_delete_all = False
                st.rerun()

    st.divider()

    st.subheader("💬 Chat History")

    # Search conversations
    search_query = st.text_input(
        "🔍 Search conversations",
        placeholder="Search chat..."
    )

    conversations = database.get_conversations()

    # Filter conversations
    if search_query:

        conversations = [
            (conversation_id, title, created_at)
            for conversation_id, title, created_at in conversations
            if search_query.lower() in title.lower()
        ]

    # Group chats by date
    grouped_chats = {
        "Today": [],
        "Yesterday": [],
        "Older": []
    }

    for conversation_id, title, created_at in conversations:

        category = get_date_category(created_at)

        grouped_chats[category].append(
            (conversation_id, title)
        )

    # Display grouped chats
    for category, chats in grouped_chats.items():

        if chats:

            st.markdown(f"**{category}**")

            for conversation_id, title in chats:

                col1, col2, col3 = st.columns([3, 1, 1])

                with col1:

                    if st.button(
                        title,
                        key=f"chat_{conversation_id}",
                        use_container_width=True
                    ):

                        load_chat(conversation_id)
                        st.rerun()

                with col2:

                    if st.button(
                        "✏️",
                        key=f"rename_{conversation_id}"
                    ):

                        st.session_state.rename_chat_id = conversation_id
                        st.session_state.rename_chat_title = title
                        st.rerun()

                with col3:

                    if st.button(
                        "🗑️",
                        key=f"delete_{conversation_id}"
                    ):

                        database.delete_conversation(conversation_id)

                        if st.session_state.active_chat == conversation_id:
                            start_new_chat()

                        st.rerun()

    # Rename conversation
    if "rename_chat_id" in st.session_state:

        st.divider()
        st.subheader("✏️ Rename Conversation")

        new_title = st.text_input(
            "New conversation name",
            value=st.session_state.rename_chat_title,
            key=f"rename_input_{st.session_state.rename_chat_id}"
        )

        if st.button("Save New Name"):

            if new_title.strip():

                database.update_title(
                    st.session_state.rename_chat_id,
                    new_title.strip()
                )

                del st.session_state.rename_chat_id
                del st.session_state.rename_chat_title

                st.rerun()

        if st.button("Cancel Rename"):

            del st.session_state.rename_chat_id
            del st.session_state.rename_chat_title

            st.rerun()

    if not conversations:
        st.caption("No conversations found.")

    st.divider()

    st.subheader("⚙️ Model Information")

    st.write("Google Gemini")
    st.caption(f"Model: {MODEL}")
    st.caption("Built with Python and Streamlit")


# MAIN CHAT AREA

active_id = st.session_state.active_chat

if active_id is None:

    start_new_chat()
    st.rerun()


# Load messages
messages = database.get_messages(active_id)

st.title("💬 Chat")
st.caption("Your personal AI assistant")


# Clear current chat
if st.button("🧹 Clear Current Chat"):

    database.clear_messages(active_id)

    st.session_state.chat = client.chats.create(
        model=MODEL
    )

    st.rerun()


# Download conversation
if messages:

    chat_text = ""

    for role, content, created_at in messages:

        speaker = "You" if role == "user" else "Gemini"

        local_time = format_timestamp(created_at)

        chat_text += (
            f"{speaker} ({local_time}): "
            f"{content}\n\n"
        )

    st.download_button(
        label="📥 Download Conversation",
        data=chat_text,
        file_name="my_chat_history.txt",
        mime="text/plain"
    )


# Display saved messages
for role, content, created_at in messages:

    with st.chat_message(role):

        st.caption(
            f"🕒 {format_timestamp(created_at)}"
        )

        st.write(content)


# USER INPUT
if prompt := st.chat_input("Ask me anything..."):

    # Save user message
    database.save_message(
        active_id,
        "user",
        prompt
    )

    if len(messages) == 0:

        database.update_title(
            active_id,
            prompt[:30]
        )

    # Display user message immediately
    with st.chat_message("user"):

        st.caption(f"🕒 {current_ist_time()}")
        st.write(prompt)

    try:

        # Display Gemini response
        with st.chat_message("assistant"):

            with st.spinner("Thinking..."):

                gemini_prompt = prompt
                source_pages = []

                # Check if PDF is loaded
                if st.session_state.get("document_pages"):

                    relevant_chunks = retrieve_relevant_chunks(
                        st.session_state.document_pages,
                        prompt,
                        top_k=17
                    )

                    if relevant_chunks:

                        context = "\n\n".join(
                            f"Page {chunk['page']}:\n{chunk['text']}"
                            for chunk in relevant_chunks
                        )

                        source_pages = sorted(set(
                            chunk["page"] for chunk in relevant_chunks
                        ))

                        gemini_prompt = f"""
Answer the question using the PDF context below.

Rules:
- Use the PDF context as your source.
- If the answer is unavailable, say so.
- Do not invent information.

PDF CONTEXT:
{context}

USER QUESTION:
{prompt}
"""

                # Send request to Gemini
                response = st.session_state.chat.send_message(
                    gemini_prompt
                )

            answer = response.text

            st.caption(f"🕒 {current_ist_time()}")

            st.write(answer)

            if source_pages:
                st.caption(
                    "📄 Sources: " +
                    ", ".join(f"Page {page}" for page in source_pages)
                )

        # Save Gemini response
        database.save_message(
            active_id,
            "assistant",
            answer
        )

    except Exception as e:

        error_message = str(e)

        if "429" in error_message or "RESOURCE_EXHAUSTED" in error_message:

            st.error(
                "⚠️ Gemini API limit reached. Please try again later."
            )

        elif "503" in error_message or "UNAVAILABLE" in error_message:

            st.error(
                "⚠️ Gemini is temporarily busy. Please try again shortly."
            )

        elif "400" in error_message or "INVALID_ARGUMENT" in error_message:

            st.error(
                "⚠️ Invalid request. Please try a different message."
            )

        else:

            st.error(
                "⚠️ Something went wrong. "
                "Please check your internet connection and try again."
            )
