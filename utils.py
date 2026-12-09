# utils.py

import re
import time
import requests
import streamlit as st
from googleapiclient.discovery import build


def stream_text(text):
    placeholder = st.empty()
    current = ""
    for line in text.split("\n"):
        current += line + "\n"
        placeholder.markdown(current)
        time.sleep(0.08)


def fetch_topic_images(query, api_key, count=2):
    if not api_key:
        return []
    try:
        response = requests.get(
            "https://api.pexels.com/v1/search",
            headers={"Authorization": api_key},
            params={"query": query, "per_page": count},
            timeout=10
        )
        response.raise_for_status()
        data = response.json()
        photos = data.get("photos", [])
        return [photo["src"]["large"] for photo in photos[:count]]
    except Exception:
        return []


def show_story_images(topic, api_key):
    images = fetch_topic_images(topic, api_key, count=2)
    if not images:
        st.info("No images found.")
        return
    st.markdown("## 🖼️ Story Images")
    col1, col2 = st.columns(2)
    with col1:
        st.image(images[0], use_container_width=True)
    if len(images) > 1:
        with col2:
            st.image(images[1], use_container_width=True)


def fetch_topic_video(query, youtube_key):
    if not youtube_key:
        return None
    try:
        youtube = build("youtube", "v3", developerKey=youtube_key)
        response = youtube.search().list(
            part="snippet",
            q=query,
            maxResults=1,
            type="video",
            safeSearch="moderate",
            videoEmbeddable="true"
        ).execute()
        items = response.get("items", [])
        if items:
            video_id = items[0]["id"]["videoId"]
            return f"https://www.youtube.com/watch?v={video_id}"
    except Exception:
        return None
    return None


def extract_steps(text, max_steps=8):
    steps = []
    for line in text.split("\n"):
        line = line.strip()
        match = re.match(r"^(?:\d+[\.\)]|[-*•])\s*(.+)", line)
        if match:
            steps.append(match.group(1).replace("**", "").strip())
    return steps[:max_steps]


# ----------------------------
# Quiz Parser (state-machine based, strips markdown, handles multi-line)
# ----------------------------
def parse_quiz(text, max_questions=10):
    text = text.replace("**", "")
    quizzes = []
    blocks = re.split(r"Question\s*#?\s*\d+\s*:?", text, flags=re.IGNORECASE)

    for block in blocks[1:]:
        lines = [x.strip() for x in block.split("\n") if x.strip()]

        question_lines = []
        options = []
        answer = ""
        explanation_lines = []
        mode = "question"

        for line in lines:
            if re.match(r"^[A-D][\.\)]", line):
                mode = "options"
                options.append(line)
                continue

            if line.lower().startswith("answer"):
                mode = "answer"
                if ":" in line:
                    answer = line.split(":", 1)[1].strip()
                continue

            if line.lower().startswith("explanation"):
                mode = "explanation"
                if ":" in line:
                    rest = line.split(":", 1)[1].strip()
                    if rest:
                        explanation_lines.append(rest)
                continue

            if mode == "question":
                question_lines.append(line)
            elif mode == "answer" and not answer:
                answer = line.strip()
            elif mode == "explanation":
                explanation_lines.append(line)

        if question_lines or options:
            quizzes.append({
                "question": " ".join(question_lines).strip(),
                "options": options,
                "answer": answer,
                "explanation": " ".join(explanation_lines).strip()
            })

    return quizzes[:max_questions]


# ----------------------------
# Flashcard Parser (state-machine based, strips markdown, handles multi-line)
# ----------------------------
def parse_flashcards(text, max_cards=10):
    text = text.replace("**", "")
    cards = []
    blocks = re.split(r"Flashcard\s*#?\s*\d+", text, flags=re.IGNORECASE)

    for block in blocks[1:]:
        lines = [x.strip() for x in block.split("\n") if x.strip()]

        question_lines = []
        answer_lines = []
        explanation_lines = []
        mode = None

        for line in lines:
            if line.lower().startswith("question"):
                mode = "question"
                if ":" in line:
                    rest = line.split(":", 1)[1].strip()
                    if rest:
                        question_lines.append(rest)
                continue

            if line.lower().startswith("answer"):
                mode = "answer"
                if ":" in line:
                    rest = line.split(":", 1)[1].strip()
                    if rest:
                        answer_lines.append(rest)
                continue

            if line.lower().startswith("explanation"):
                mode = "explanation"
                if ":" in line:
                    rest = line.split(":", 1)[1].strip()
                    if rest:
                        explanation_lines.append(rest)
                continue

            if mode == "question":
                question_lines.append(line)
            elif mode == "answer":
                answer_lines.append(line)
            elif mode == "explanation":
                explanation_lines.append(line)

        if question_lines:
            cards.append({
                "question": " ".join(question_lines).strip(),
                "answer": "\n".join(answer_lines).strip(),
                "explanation": "\n".join(explanation_lines).strip()
            })

    return cards[:max_cards]
