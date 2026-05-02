import gradio as gr

from services.router import handle_user_message


APP_TITLE = "PromathAI Math Coach"


def build_memory_context(message: str, history: list) -> str:
    """
    Add short conversation memory.

    This version supports both Gradio history formats:
    1. Tuple format: (user_message, assistant_message)
    2. Message format: {"role": "user", "content": "..."}
    """
    if not history:
        return message

    recent_turns = history[-6:]
    memory_lines = []

    for turn in recent_turns:
        # Newer Gradio format: dictionary messages
        if isinstance(turn, dict):
            role = turn.get("role", "unknown")
            content = turn.get("content", "")

            if content:
                memory_lines.append(f"{role.capitalize()}: {content}")

        # Older Gradio format: tuple/list pairs
        elif isinstance(turn, (list, tuple)) and len(turn) >= 2:
            user_msg = turn[0]
            assistant_msg = turn[1]

            if user_msg:
                memory_lines.append(f"User: {user_msg}")
            if assistant_msg:
                memory_lines.append(f"Assistant: {assistant_msg}")

    memory_context = "\n".join(memory_lines)

    return (
        "Previous conversation context:\n"
        f"{memory_context}\n\n"
        "Current user message:\n"
        f"{message}"
    )


def chat_response(message: str, history: list) -> str:
    """
    Main Gradio chat function.
    Gradio provides history, and we pass recent memory into the router.
    """
    message_with_memory = build_memory_context(message, history)
    return handle_user_message(message_with_memory)


description = """
PromathAI Math Coach helps Grade 7-8 students solve math problems, match questions to curriculum acquisitions, and generate similar or harder questions.

Try:
- Solve this: Two bells ring every 12 and 18 minutes. When will they ring together again?
- Which acquisition does this problem belong to?
- Create a similar question and a harder question for this problem.
"""


demo = gr.ChatInterface(
    fn=chat_response,
    title=APP_TITLE,
    description=description,
    chatbot=gr.Chatbot(height=500),
    textbox=gr.Textbox(
        placeholder="Ask a Grade 7-8 math question...",
        container=False,
        scale=7,
    ),
)


if __name__ == "__main__":
    demo.launch()