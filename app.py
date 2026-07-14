import streamlit as st
import os
import re
from utils import get_ai_response
from prompts import MODE_INSTRUCTIONS

# 1. Page Configuration
st.set_page_config(
    page_title="Study Buddy AI",
    page_icon="🎓",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 2. CSS Styling Load
def load_css(file_name):
    css_path = os.path.join(os.path.dirname(__file__), file_name)
    if os.path.exists(css_path):
        with open(css_path, "r", encoding="utf-8") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css("styles.css")

# 3. Session State Initialization
if "messages" not in st.session_state:
    st.session_state.messages = []

if "active_mode" not in st.session_state:
    st.session_state.active_mode = None

if "topics_covered" not in st.session_state:
    st.session_state.topics_covered = []

if "suggested_input" not in st.session_state:
    st.session_state.suggested_input = None

# Helper to clear only history but keep topics
def clear_chat_history():
    st.session_state.messages = []
    st.session_state.suggested_input = None

# Helper to reset everything (New Chat)
def reset_entire_session():
    st.session_state.messages = []
    st.session_state.active_mode = None
    st.session_state.suggested_input = None
    st.session_state.topics_covered = []

# 4. Parsing Helpers for Interactive Elements
def parse_suggestions(text):
    """
    Parses suggested follow-up questions from the end of the AI response.
    Returns the cleaned text (excluding suggestions block) and a list of questions.
    """
    # Match headers like "Suggested follow-ups:" or similar and extract bulleted items
    pattern = r"(?:Suggested follow-ups|Suggested questions|Suggestions):\s*\n((?:[-*•]\s+.*\n?)+)"
    match = re.search(pattern, text, re.IGNORECASE)
    if match:
        block = match.group(1)
        questions = [line.strip("-*• ").strip() for line in block.strip().split("\n") if line.strip()]
        clean_text = text[:match.start()].strip()
        return clean_text, questions
    return text, []

def parse_quiz_options(text):
    """
    Parses multiple choice options (A, B, C, D) from the text.
    Returns a list of options (e.g. ['A) Option text', 'B) Option text', ...])
    """
    pattern = r"([A-D])[\)\.]\s+([^\n]+)"
    matches = re.findall(pattern, text)
    if matches:
        return [f"{m[0]}) {m[1].strip()}" for m in matches]
    return []

# 5. Sidebar Layout
with st.sidebar:
    st.markdown("<h1>🎓 Study Buddy AI</h1>", unsafe_allow_html=True)
    st.caption("Your encouraging, analogy-loving learning companion.")
    st.markdown("---")
    
    # Session Controls
    col_nc, col_cc = st.columns(2)
    with col_nc:
        if st.button("🔄 New Chat", key="sidebar_new_chat", help="Reset chat history, modes, and progress"):
            reset_entire_session()
            st.rerun()
    with col_cc:
        if st.button("🗑️ Clear Chat", key="sidebar_clear_chat", help="Clear chat history only"):
            clear_chat_history()
            st.rerun()
            
    # About Section
    with st.expander("ℹ️ About Study Buddy AI"):
        st.markdown("""
        **Study Buddy AI** is a personalized learning companion powered by Google Gemini.
        
        **Core Design Philosophy:**
        - **Analogies first:** Explains complex ideas using real-world comparisons.
        - **Formatting:** Uses emojis, bullet points, and clean syntax-highlighted code blocks.
        - **Interactive:** Offers multiple specialized learning modes.
        """)
        
    # Progress Tracker
    st.markdown("---")
    st.markdown("### 📈 Today's Progress")
    if not st.session_state.topics_covered:
        st.info("No topics covered yet today. Start asking questions to populate this!")
    else:
        for topic in st.session_state.topics_covered:
            st.markdown(f"✅ **{topic}**")
            
    # Manual Progress Add
    manual_topic = st.text_input("Add a topic manually:", key="manual_topic_input")
    if st.button("➕ Add Topic", key="add_topic_btn", use_container_width=True):
        if manual_topic.strip():
            clean_topic = manual_topic.strip().title()
            if clean_topic not in st.session_state.topics_covered:
                st.session_state.topics_covered.append(clean_topic)
            st.rerun()
            
    if st.session_state.topics_covered:
        if st.button("🧹 Clear Progress", key="clear_progress_btn", use_container_width=True):
            st.session_state.topics_covered = []
            st.rerun()
            
    # Chat Download
    if st.session_state.messages:
        st.markdown("---")
        chat_text = "🎓 STUDY BUDDY AI CONVERSATION LOG\n"
        chat_text += "========================================\n\n"
        for msg in st.session_state.messages:
            role_label = "STUDY BUDDY" if msg["role"] == "assistant" else "YOU"
            chat_text += f"[{role_label}]:\n{msg['content']}\n"
            chat_text += "----------------------------------------\n\n"
        
        st.download_button(
            label="📥 Download Chat Log",
            data=chat_text,
            file_name="study_buddy_chat.txt",
            mime="text/plain",
            use_container_width=True
        )

# 6. Main App Body Header
st.markdown('<h1 class="gradient-text">🎓 Study Buddy AI</h1>', unsafe_allow_html=True)
st.markdown('<p class="sub-header">Learn concepts simply with analogies, code debugging, custom quizzes, and structured study plans.</p>', unsafe_allow_html=True)

# 7. Quick Action Cards/Buttons Logic
def render_quick_actions(is_empty=True):
    if is_empty:
        st.write("💡 *Select a learning mode below or write custom messages at the bottom:*")
    
    col1, col2, col3 = st.columns(3)
    with col1:
        if st.button("📖 Explain Topic", key="qa_explain", use_container_width=True):
            st.session_state.active_mode = "Explain Topic"
            st.rerun()
    with col2:
        if st.button("📝 Quiz Me", key="qa_quiz", use_container_width=True):
            st.session_state.active_mode = "Quiz Me"
            st.rerun()
    with col3:
        if st.button("🎯 Practice Questions", key="qa_practice", use_container_width=True):
            st.session_state.active_mode = "Practice Questions"
            st.rerun()
            
    col4, col5, col6 = st.columns(3)
    with col4:
        if st.button("📄 Summarize Notes", key="qa_summarize", use_container_width=True):
            st.session_state.active_mode = "Summarize Notes"
            st.rerun()
    with col5:
        if st.button("💻 Debug Code", key="qa_debug", use_container_width=True):
            st.session_state.active_mode = "Debug Code"
            st.rerun()
    with col6:
        if st.button("📅 Study Plan", key="qa_plan", use_container_width=True):
            st.session_state.active_mode = "Study Plan"
            st.rerun()

if not st.session_state.messages:
    render_quick_actions(is_empty=True)
else:
    with st.expander("⚡ Switch Mode / Quick Actions"):
        render_quick_actions(is_empty=False)

# 8. Active Mode Banner
if st.session_state.active_mode:
    col_indicator, col_clear = st.columns([5, 1])
    with col_indicator:
        st.markdown(
            f'<div class="mode-indicator">💡 Active Mode: <strong>{st.session_state.active_mode}</strong></div>',
            unsafe_allow_html=True
        )
    with col_clear:
        if st.button("Clear", key="clear_active_mode_btn", use_container_width=True):
            st.session_state.active_mode = None
            st.rerun()

st.markdown("---")

# 9. Render Chat History
for i, msg in enumerate(st.session_state.messages):
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant":
            # Strip suggestions block for previous messages to prevent duplicate button styling in history
            clean_text, _ = parse_suggestions(msg["content"])
            st.markdown(clean_text)
        else:
            st.markdown(msg["content"])

# 10. Suggested follow-ups or multiple-choice options for the last message
if st.session_state.messages and st.session_state.messages[-1]["role"] == "assistant":
    last_assistant_content = st.session_state.messages[-1]["content"]
    
    # Check if there are multiple choice options inside the question
    options = parse_quiz_options(last_assistant_content)
    if options:
        st.markdown("<p style='font-size:0.92rem; font-weight:600; color:var(--text-muted); margin-bottom:0.5rem;'>📝 Select your answer:</p>", unsafe_allow_html=True)
        col_opt1, col_opt2 = st.columns(2)
        for idx, opt in enumerate(options):
            target_col = col_opt1 if idx % 2 == 0 else col_opt2
            with target_col:
                # E.g. button displays "A) Option text"
                # Extract first character as choice (A, B, C, D)
                opt_key = opt.split(")")[0].strip()
                if st.button(opt, key=f"opt_btn_{idx}", use_container_width=True):
                    st.session_state.suggested_input = f"My answer is: {opt_key}"
                    st.rerun()
    else:
        # Otherwise look for suggested follow-up chips
        _, suggestions = parse_suggestions(last_assistant_content)
        if suggestions:
            st.markdown("<p style='font-size:0.92rem; font-weight:600; color:var(--text-muted); margin-bottom:0.5rem;'>💡 Try asking:</p>", unsafe_allow_html=True)
            col_sug1, col_sug2 = st.columns(2)
            for idx, sug in enumerate(suggestions):
                target_col = col_sug1 if idx % 2 == 0 else col_sug2
                with target_col:
                    if st.button(f"💬 {sug}", key=f"sug_btn_{idx}", use_container_width=True):
                        st.session_state.suggested_input = sug
                        st.rerun()

# 11. Chat Input Processing
chat_input = st.chat_input("Ask your Study Buddy anything...")

# Decide if we are handling a text input or a clicked chip
query_to_process = None
if chat_input:
    query_to_process = chat_input
elif st.session_state.suggested_input:
    query_to_process = st.session_state.suggested_input
    st.session_state.suggested_input = None

if query_to_process:
    # Append the user's message to visible chat state
    st.session_state.messages.append({"role": "user", "content": query_to_process})
    
    # Auto-extract and track topic in progress tracker when in "Explain Topic" mode
    if st.session_state.active_mode == "Explain Topic":
        extracted_topic = query_to_process.strip()
        # Strip common prefixes like "Explain", "What is", etc.
        extracted_topic = re.sub(r'^(explain|what is|tell me about|how does)\s+', '', extracted_topic, flags=re.IGNORECASE)
        extracted_topic = extracted_topic.strip().title()
        if extracted_topic and len(extracted_topic) < 50:
            if extracted_topic not in st.session_state.topics_covered:
                st.session_state.topics_covered.append(extracted_topic)
                
    # Prepare payload for API
    api_messages = []
    # Copy previous history
    for m in st.session_state.messages[:-1]:
        api_messages.append({"role": m["role"], "content": m["content"]})
        
    # Prepend instructions for the active mode onto the latest message
    mode_prefix = MODE_INSTRUCTIONS.get(st.session_state.active_mode, "")
    api_messages.append({
        "role": "user",
        "content": f"{mode_prefix}\n\n{query_to_process}" if mode_prefix else query_to_process
    })
    
    # Display temporary assistant loading block
    with st.chat_message("assistant"):
        with st.spinner("Writing response..."):
            response_content = get_ai_response(api_messages, st.session_state.active_mode)
            st.markdown(response_content)
            
    # Save the generated reply to chat history
    st.session_state.messages.append({"role": "assistant", "content": response_content})
    
    # Turn-based modes reset (keep Quiz Me active for conversational loops)
    if st.session_state.active_mode != "Quiz Me":
        st.session_state.active_mode = None
        
    st.rerun()
