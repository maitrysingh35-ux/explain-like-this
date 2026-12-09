# ask_ai.py
import streamlit as st
from groq import Groq


def ask_ai(messages, groq_key):
    """Send a multi-turn chat message list to Groq and return the reply text."""
    client = Groq(api_key=groq_key)
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=messages,
        temperature=0.6,
        max_tokens=500
    )
    return response.choices[0].message.content


def render_ask_ai_tab(groq_key, context):
    """
    Renders the full 'Ask AI' chat tab.

    groq_key: the Groq API key (or None)
    context: dict like {"topic":..., "style":..., "explanation":...} or None
             (this is st.session_state.home_result from app.py)
    """
    st.markdown("### 💬 Ask follow-up questions")

    if context:
        st.caption(f"Currently discussing: **{context['topic']}** ({context['style']})")
    else:
        st.info("Generate an explanation on the Home tab first, then come back here to ask follow-up questions about it.")

    if "chat_history" not in st.session_state:
        st.session_state.chat_history = []

    for msg in st.session_state.chat_history:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    user_question = st.chat_input("Ask a question about the topic...")

    if user_question:
        st.session_state.chat_history.append({"role": "user", "content": user_question})
        with st.chat_message("user"):
            st.markdown(user_question)

        if not groq_key:
            with st.chat_message("assistant"):
                st.error("GROQ_API_KEY not found.")
        else:
            with st.chat_message("assistant"):
                with st.spinner("Thinking..."):
                    try:
                        system_prompt = (
                            "You are a friendly, patient tutor helping a student understand "
                            "a topic better through follow-up questions. Keep answers short, "
                            "clear, and use simple sentences on separate lines rather than "
                            "long paragraphs."
                        )
                        if context:
                            system_prompt += (
                                f"\n\nThe student was just learning about: {context['topic']}.\n"
                                f"Here is the explanation they already read:\n{context['explanation'][:1500]}"
                            )

                        messages = [{"role": "system", "content": system_prompt}]
                        for m in st.session_state.chat_history[-6:]:
                            messages.append({"role": m["role"], "content": m["content"]})

                        reply = ask_ai(messages, groq_key)
                        st.markdown(reply)
                        st.session_state.chat_history.append({"role": "assistant", "content": reply})

                    except Exception as e:
                        st.error(f"Something went wrong: {e}")

    if st.session_state.chat_history:
        if st.button("🗑️ Clear chat", key="clear_chat"):
            st.session_state.chat_history = []
            st.rerun()
