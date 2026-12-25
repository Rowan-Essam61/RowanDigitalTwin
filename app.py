import gradio as gr

from agent import run_agent


def chat(message, history):

    formatted_history = []

    for item in history or []:

        # New Gradio history format
        if isinstance(item, dict):

            if item.get("role") in ["user", "assistant"]:
                formatted_history.append({
                    "role": item["role"],
                    "content": item["content"]
                })

        # Older Gradio history format
        elif isinstance(item, (list, tuple)) and len(item) == 2:

            user_message, assistant_message = item

            if user_message:
                formatted_history.append({
                    "role": "user",
                    "content": user_message
                })

            if assistant_message:
                formatted_history.append({
                    "role": "assistant",
                    "content": assistant_message
                })

    response = run_agent(
        user_message=message,
        chat_history=formatted_history
    )

    return response


demo = gr.ChatInterface(
    fn=chat,
    title="Rowan Essam - Digital Twin",
    description=(
        "Hello! I am Rowan's digital twin. "
        "Ask me about my academic background, "
        "professional interests, and teaching."
    ),
    textbox=gr.Textbox(
        placeholder="Ask me something...",
        container=False
    )
)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 7860))
    demo.launch(
        server_name="0.0.0.0",
        server_port=port
    )