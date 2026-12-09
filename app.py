import streamlit as st
from groq import Groq
import io

from prompts import STYLE_PROMPTS
from storage import record_topic, get_progress
from export_utils import export_to_docx, export_to_pdf, export_to_pptx

from utils import (
    stream_text,
    extract_steps,
    fetch_topic_video,
    show_story_images,
    parse_quiz,
    parse_flashcards
)

from diagrams import draw_step_diagram
from quiz import show_quiz, show_flashcards
from voice_input import voice_input_button, consume_voice_topic
from ask_ai import render_ask_ai_tab
from web_search import fetch_recent_context

# -------------------------------
# PAGE CONFIG
# -------------------------------
st.set_page_config(page_title="Explain Like This", page_icon="🧠", layout="wide")

# -------------------------------
# API KEYS
# -------------------------------
try:
    groq_key = st.secrets["GROQ_API_KEY"]
except Exception:
    groq_key = None
try:
    pexels_key = st.secrets["PEXELS_API_KEY"]
except Exception:
    pexels_key = None
try:
    youtube_key = st.secrets["YOUTUBE_API_KEY"]
except Exception:
    youtube_key = None
try:
    tavily_key = st.secrets["TAVILY_API_KEY"]
except Exception:
    tavily_key = None

# -------------------------------
# STYLE METADATA
# -------------------------------
HOME_STYLES = [
    {"key": "Simple Words", "icon": "💬", "desc": "Easy, everyday language."},
    {"key": "Storytelling", "icon": "📖", "desc": "Learn through a fun story."},
    {"key": "Real Examples", "icon": "🌍", "desc": "Real-world examples."},
    {"key": "Step-by-Step", "icon": "🪜", "desc": "A visual, numbered map."},
    {"key": "Concise Summary", "icon": "⚡", "desc": "Short and to the point."},
]
PRACTICE_STYLES = [
    {"key": "Quiz Mode", "icon": "📝", "desc": "Test yourself with MCQs."},
    {"key": "Flashcards", "icon": "🃏", "desc": "Flip cards to review."},
    {"key": "Exam Answer", "icon": "🎓", "desc": "Exam-style structured answer."},
    {"key": "Analogy Mode", "icon": "🔗", "desc": "Understand via analogies."},
]

# -------------------------------
# SESSION STATE INIT
# -------------------------------
if "home_style" not in st.session_state:
    st.session_state.home_style = "Simple Words"
if "practice_style" not in st.session_state:
    st.session_state.practice_style = "Quiz Mode"
if "home_topic" not in st.session_state:
    st.session_state.home_topic = ""
if "practice_topic" not in st.session_state:
    st.session_state.practice_topic = ""
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "home_result" not in st.session_state:
    st.session_state.home_result = None
if "practice_result" not in st.session_state:
    st.session_state.practice_result = None

consume_voice_topic()

# -------------------------------
# CUSTOM CSS
# -------------------------------
st.markdown("""
<style>
.style-card {border:2px solid #E5E7EB;border-radius:14px;padding:16px 12px;text-align:center;background:white;margin-bottom:6px;transition:0.15s;}
.style-card-selected {border:2px solid #2563EB;box-shadow:0 4px 14px rgba(37,99,235,0.18);}
.style-card-icon {font-size:30px;margin-bottom:6px;}
.style-card-title {font-weight:700;font-size:15px;color:#1E293B;margin-bottom:4px;}
.style-card-desc {font-size:12px;color:#64748B;}
</style>
""", unsafe_allow_html=True)


# -------------------------------
# STYLE CARD RENDERING (with Select button)
# -------------------------------
def render_style_cards(styles, session_key, cols_per_row=3):
    cols = st.columns(cols_per_row)
    for i, style in enumerate(styles):
        col = cols[i % cols_per_row]
        with col:
            selected = st.session_state[session_key] == style["key"]
            card_class = "style-card style-card-selected" if selected else "style-card"

            st.markdown(
                f"""
                <div class="{card_class}">
                    <div class="style-card-icon">{style['icon']}</div>
                    <div class="style-card-title">{style['key']}</div>
                    <div class="style-card-desc">{style['desc']}</div>
                </div>
                """,
                unsafe_allow_html=True
            )

            button_label = "✅ Selected" if selected else "🔘 Select"
            if st.button(button_label, key=f"{session_key}_{style['key']}", use_container_width=True):
                st.session_state[session_key] = style["key"]
                st.rerun()


# -------------------------------
# GENERATE EXPLANATION
# -------------------------------
def generate_explanation(topic, style):
    client = Groq(api_key=groq_key)
    prompt = STYLE_PROMPTS[style].format(topic=topic)

    recent_context = fetch_recent_context(topic, tavily_key)
    used_recent_data = bool(recent_context)
    if recent_context:
        prompt += (
            "\n\nHere is some recent, real-world context you should incorporate "
            "naturally into your answer where relevant:\n" + recent_context
        )

    response = client.chat.completions.create(
               model="openai/gpt-oss-20b",       
        messages=[
            {
                "role": "system",
                "content": """
You are an expert teacher.
Rules:
- Use headings
- Use bullets
- Use short sentences
- Always format beautifully
"""
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=3000
    )

    return response.choices[0].message.content, used_recent_data


def render_export_buttons(topic, style, explanation, key_prefix):
    col1, col2, col3 = st.columns(3)
    with col1:
        try:
            pdf_buffer = export_to_pdf(topic, style, explanation)
            st.download_button("📄 Download PDF", pdf_buffer, f"{topic}.pdf", "application/pdf", key=f"{key_prefix}_pdf")
        except Exception as e:
            st.caption(f"PDF export failed: {e}")
    with col2:
        try:
            docx_buffer = export_to_docx(topic, style, explanation)
            st.download_button("📝 Download DOCX", docx_buffer, f"{topic}.docx", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", key=f"{key_prefix}_docx")
        except Exception as e:
            st.caption(f"DOCX export failed: {e}")
    with col3:
        try:
            pptx_buffer = export_to_pptx(topic, style, explanation)
            st.download_button("📊 Download PPTX", pptx_buffer, f"{topic}.pptx", "application/vnd.openxmlformats-officedocument.presentationml.presentation", key=f"{key_prefix}_pptx")
        except Exception as e:
            st.caption(f"PPTX export failed: {e}")


def render_mind_map(topic, steps, key_prefix):
    """Shared NetworkX-based mind map renderer (topic in center, steps as connected nodes)."""
    import networkx as nx
    import matplotlib.pyplot as plt

    st.markdown("## 🗺️ Visual Mind Map")

    G = nx.Graph()
    G.add_node(topic)
    for step in steps:
        G.add_node(step)
        G.add_edge(topic, step)

    fig, ax = plt.subplots(figsize=(6, 4))
    pos = nx.spring_layout(G, seed=42)
    nx.draw(
        G, pos, with_labels=True, node_color="#A7C7E7",
        node_size=2000, font_size=10, font_weight="bold",
        edge_color="#555", width=1.5, ax=ax
    )
    st.pyplot(fig, use_container_width=True)

    image_buffer = io.BytesIO()
    fig.savefig(image_buffer, format="png", dpi=300, bbox_inches="tight", facecolor="white")
    image_buffer.seek(0)
    st.download_button(
        "⬇️ Download Mind Map PNG",
        image_buffer,
        f"{topic}_mindmap.png",
        "image/png",
        key=f"{key_prefix}_download_mindmap"
    )


# -------------------------------
# HEADER
# -------------------------------
progress = get_progress()
top_left, top_right = st.columns([4, 1])
with top_left:
    st.title("🧠 Explain Like This")
    st.caption("Learn any topic in the style that works best for you.")
with top_right:
    st.metric("🔥 Day Streak", progress["streak"])

tab_home, tab_dashboard, tab_chat = st.tabs(["🏠 Home", "📊 Dashboard", "💬 Ask AI"])


# ===============================
# HOME TAB
# ===============================
with tab_home:
    topic_col, mic_col = st.columns([5, 1])
    with topic_col:
        topic = st.text_input("Enter a topic", value=st.session_state.home_topic, placeholder="Example: Photosynthesis", key="home_topic_field")
    with mic_col:
        st.write("")
        voice_input_button()

    st.markdown("#### Choose Learning Style")
    render_style_cards(HOME_STYLES, "home_style", cols_per_row=3)

    style = st.session_state.home_style
    st.divider()

    if st.button("🚀 Generate Explanation", use_container_width=True, type="primary", key="home_generate"):
        if topic.strip() == "":
            st.warning("Please enter a topic.")
        elif not groq_key:
            st.error("GROQ_API_KEY not found.")
        else:
            with st.spinner("Generating explanation..."):
                try:
                    explanation, used_recent_data = generate_explanation(topic, style)
                    record_topic(topic, style)
                    st.session_state.home_result = {
                        "topic": topic,
                        "style": style,
                        "explanation": explanation,
                        "used_recent_data": used_recent_data,
                    }
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                    st.session_state.home_result = None

    result = st.session_state.home_result
    if result:
        r_topic = result["topic"]
        r_style = result["style"]
        explanation = result["explanation"]

        st.markdown("## 📖 Explanation")
        st.markdown(explanation)

        st.markdown("##### 📤 Export this explanation")
        render_export_buttons(r_topic, r_style, explanation, key_prefix="home")

        if r_style == "Storytelling":
            show_story_images(r_topic, pexels_key)
            video = fetch_topic_video(r_topic, youtube_key)
            if video:
                st.markdown("## 🎬 Related Video")
                st.video(video)

        if r_style == "Step-by-Step":
            steps = extract_steps(explanation)
            if steps:
                st.markdown("## 🗺️ Visual Learning Map")
                fig = draw_step_diagram(r_topic, steps)
                st.pyplot(fig, use_container_width=True)

                image_buffer = io.BytesIO()
                fig.savefig(image_buffer, format="png", dpi=300, bbox_inches="tight", facecolor="white")
                image_buffer.seek(0)

                st.download_button("⬇️ Download Visual Map PNG", image_buffer, f"{r_topic}_visual_map.png", "image/png", key="home_download_map")
            else:
                st.info("No steps detected. Try generating again.")


# ===============================
# DASHBOARD TAB
# ===============================
with tab_dashboard:
    progress = get_progress()

    st.markdown("### Your Learning Progress")
    m1, m2, m3 = st.columns(3)
    m1.metric("🔥 Day Streak", progress["streak"])
    m2.metric("📚 Topics Explored", progress["total_explained"])
    m3.metric("🕘 Recent Topics", len(progress["recent_searches"]))

    percent = min(progress["total_explained"] * 5, 100)
    st.progress(percent / 100)
    st.caption(f"Progress: {percent}%")

    st.divider()
    st.markdown("### 🕘 Recent Searches")

    if not progress["recent_searches"]:
        st.info("No topics explored yet — head to the Home tab to get started!")
    else:
        for entry in progress["recent_searches"]:
            r_col1, r_col2 = st.columns([3, 2])
            r_col1.write(f"**{entry['topic']}**")
            r_col2.caption(entry["style"])

    st.divider()
    st.markdown("### 🎯 Practice & Review")
    st.caption("Quiz yourself, review flashcards, get exam-style answers, or learn via analogies.")

    practice_topic = st.text_input("Enter a topic to practice", value=st.session_state.practice_topic, placeholder="Example: Photosynthesis", key="practice_topic_field")
    render_style_cards(PRACTICE_STYLES, "practice_style", cols_per_row=4)

    practice_style = st.session_state.practice_style
    if st.button("🚀 Generate", use_container_width=True, type="primary", key="practice_generate"):
        if practice_topic.strip() == "":
            st.warning("Please enter a topic.")
        elif not groq_key:
            st.error("GROQ_API_KEY not found.")
        else:
            with st.spinner("Generating..."):
                try:
                    explanation, used_recent_data = generate_explanation(practice_topic, practice_style)
                    record_topic(practice_topic, practice_style)
                    st.session_state.practice_result = {
                        "topic": practice_topic,
                        "style": practice_style,
                        "explanation": explanation,
                        "used_recent_data": used_recent_data,
                    }
                except Exception as e:
                    st.error(f"Something went wrong: {e}")
                    st.session_state.practice_result = None

    p_result = st.session_state.practice_result

    if p_result:
        p_style = p_result["style"]
        p_explanation = p_result["explanation"]

        if p_style == "Quiz Mode":
            quizzes = parse_quiz(p_explanation)
            if quizzes:
                show_quiz(quizzes)
            else:
                st.warning("Couldn't parse the quiz format. Showing raw AI output below:")
                st.markdown(p_explanation)

        elif p_style == "Flashcards":
            cards = parse_flashcards(p_explanation)
            if cards:
                show_flashcards(cards)
            else:
                st.warning("Couldn't parse the flashcard format. Showing raw AI output below:")
                st.markdown(p_explanation)

        elif p_style == "Step-by-Step":
            steps = extract_steps(p_explanation)
            if steps:
                render_mind_map(p_result["topic"], steps, key_prefix="practice")
            else:
                st.info("No steps detected for mind map.")

        else:
            st.markdown("## 📖 Explanation")
            st.markdown(p_explanation)
            st.markdown("##### 📤 Export this explanation")
            render_export_buttons(p_result["topic"], p_style, p_explanation, key_prefix="practice")


# ===============================
# CHAT TAB
# ===============================
with tab_chat:
    render_ask_ai_tab(groq_key, st.session_state.home_result)


# -------------------------------
# FOOTER
# -------------------------------
st.divider()
st.markdown(
    """
    <center>
    🧠 <b>Explain Like This</b><br>
    Learn smarter with AI ✨
    </center>
    """,
    unsafe_allow_html=True
)
