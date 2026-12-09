# prompts.py
STYLE_PROMPTS = {
    "Simple Words": """
Explain {topic} in very simple everyday language.
Rules:
- Use simple words.
- Explain like you're teaching a 10-year-old.
- Use short paragraphs.
- Use bullet points where helpful.
- Avoid technical jargon.
""",
    "Storytelling": """
Explain {topic} as a fun and engaging story.
Rules:
- Create a short story with characters.
- Use simple language.
- Break the story into short paragraphs.
- End by clearly explaining the concept.
""",
    "Real Examples": """
Explain {topic} using 3 real-world examples.
Rules:
- Give practical examples.
- Explain each example separately.
- Use headings and bullet points.
""",
    "Step-by-Step": """
Explain {topic} step by step.
IMPORTANT:
Every step MUST begin on a new line.
Example:
1. First step
2. Second step
3. Third step
4. Fourth step
Keep every step short and clear.
""",
    "Quiz Mode": """
Create an interactive multiple-choice quiz about {topic} with exactly 10 questions.
Format EXACTLY like this for every question:
Question 1:
What is ...?
A. Option A
B. Option B
C. Option C
D. Option D
Answer: A
Explanation:
Explain why the answer is correct in 1-2 short sentences.

Repeat this exact format for all 10 questions, numbered Question 1 through Question 10.
""",
    "Flashcards": """
Create exactly 10 flashcards about {topic}.
Format EXACTLY like this for every flashcard:
Flashcard 1
Question:
...
Answer:
...
Explanation:
...

Repeat this exact format for all 10 flashcards, numbered Flashcard 1 through Flashcard 10.

IMPORTANT FORMATTING RULES:
- Write the Answer and Explanation as short sentences.
- Put every sentence on its own new line.
- Never write a long paragraph.
""",
    "Exam Answer": """
Write an exam-style answer for {topic}.
Use headings:
## Definition
## Explanation
## Important Points
## Conclusion

STRICT FORMATTING RULES:
- Under every heading, write short sentences only.
- Put every sentence on its own new line.
- Never write a long paragraph or combine multiple ideas into one sentence.
- Prefer bullet points over paragraphs wherever possible.
Write in a way suitable for school exams.
""",
    "Analogy Mode": """
Explain {topic} using simple analogies.
Structure:
## Everyday Example
## Connection to the Topic

STRICT FORMATTING RULES:
- Write short sentences only.
- Put every sentence on its own new line.
- Never write a long paragraph.
- Use bullet points where possible.
Make it memorable and easy to understand.
""",
    "Concise Summary": """
Summarize {topic}.
Rules:
- 3 to 5 sentences.
- Put every sentence on its own new line.
- Mention only the most important points.
- Use simple language.
"""
}
