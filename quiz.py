# quiz.py
import streamlit as st
import html as html_lib


def _render_sentences(text):
    """Render a block of text as one bullet per sentence/line."""
    lines = [l.strip() for l in text.split("\n") if l.strip()]
    if not lines:
        return
    for line in lines:
        st.markdown(f"- {line}")


# ----------------------------
# INTERACTIVE QUIZ (instant feedback per question)
# ----------------------------
def show_quiz(quizzes):
    if not quizzes:
        st.warning("No quiz questions found.")
        return

    st.markdown("## 📝 Interactive Quiz")

    answered_count = 0

    for i, quiz in enumerate(quizzes):
        st.markdown(f"### Question {i + 1}")
        st.write(quiz["question"])

        choice = st.radio(
            "Choose one:",
            quiz["options"],
            index=None,
            key=f"quiz_{i}"
        )

        if choice is not None:
            answered_count += 1
            correct_letter = quiz["answer"].strip().upper()
            selected_letter = choice[0].upper()
            is_correct = selected_letter == correct_letter

            if is_correct:
                st.success("✅ Correct!")
            else:
                st.error(f"❌ Not quite. The correct answer is **{correct_letter}**.")

            st.markdown("**Explanation:**")
            _render_sentences(quiz["explanation"])

        st.markdown("---")

    if answered_count == len(quizzes):
        st.markdown(f"## 🎉 You've answered all {len(quizzes)} questions!")


# ----------------------------
# FLASHCARDS (real flip-card UI, click to flip)
# ----------------------------

_FLIP_CARD_CSS = """
<style>
.flip-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(190px, 1fr));
    gap: 14px;
    margin-top: 10px;
    margin-bottom: 20px;
}
.flip-card {
    background-color: transparent;
    width: 100%;
    height: 190px;
    perspective: 900px;
}
.flip-card-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transition: transform 0.5s;
    transform-style: preserve-3d;
    cursor: pointer;
}
.flip-toggle:checked ~ .flip-card-inner {
    transform: rotateY(180deg);
}
.flip-card-front, .flip-card-back {
    position: absolute;
    width: 100%;
    height: 100%;
    backface-visibility: hidden;
    border-radius: 20px;
    padding: 14px;
    box-sizing: border-box;
    display: flex;
    flex-direction: column;
    justify-content: center;
    overflow-y: auto;
}
.flip-card-front {
    background: linear-gradient(135deg, #A78BFA, #7C3AED);
    color: white;
    text-align: center;
    align-items: center;
    box-shadow: 0 4px 10px rgba(124, 58, 237, 0.25);
}
.flip-card-back {
    background: #FDF4FF;
    color: #4C1D95;
    transform: rotateY(180deg);
    border: 2px solid #A78BFA;
    font-size: 12.5px;
    text-align: left;
}
.flip-card-front .label, .flip-card-back .label {
    font-size: 10.5px;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    opacity: 0.8;
    margin-bottom: 6px;
}
.flip-card-front .qtext {
    font-size: 15px;
    font-weight: 600;
    line-height: 1.3;
}
.flip-card-back .sentence {
    margin-bottom: 3px;
    line-height: 1.4;
}
.flip-card-front .emoji-hint {
    font-size: 22px;
    margin-bottom: 6px;
}
</style>
"""


def _sentences_html(text):
    lines = [html_lib.escape(l.strip()) for l in text.split("\n") if l.strip()]
    if not lines:
        return "<div class='sentence'><i>(none provided)</i></div>"
    return "".join(f"<div class='sentence'>• {line}</div>" for line in lines)


def show_flashcards(cards):
    if not cards:
        st.warning("No flashcards found.")
        return

    st.markdown("## 🃏 Flashcards")
    st.caption("Click a card to flip it and reveal the answer.")

    cards_html = ""
    for i, card in enumerate(cards):
        question_html = html_lib.escape(card["question"])
        answer_html = _sentences_html(card["answer"])
        explanation_html = _sentences_html(card["explanation"])

        card_block = (
            '<label class="flip-card">'
            '<input type="checkbox" class="flip-toggle" style="display:none;">'
            '<div class="flip-card-inner">'
            '<div class="flip-card-front">'
            '<div class="emoji-hint">🌸</div>'
            f'<div class="label">Q{i + 1}</div>'
            f'<div class="qtext">{question_html}</div>'
            '</div>'
            '<div class="flip-card-back">'
            '<div class="label">Answer</div>'
            f'{answer_html}'
            '<div class="label" style="margin-top:6px;">Explanation</div>'
            f'{explanation_html}'
            '</div>'
            '</div>'
            '</label>'
        )
        cards_html += card_block

    css_clean = "\n".join(line.strip() for line in _FLIP_CARD_CSS.split("\n"))
    full_html = css_clean + f'<div class="flip-grid">{cards_html}</div>'

    st.markdown(full_html, unsafe_allow_html=True)
