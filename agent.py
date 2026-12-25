import json
import logging

from openai import OpenAI

from config import OPENAI_API_KEY, MODEL_NAME
from tool import tools_schema, execute_tool
from pathlib import Path


ABOUT_ME_PATH = "about_me.md"

with open(ABOUT_ME_PATH, "r", encoding="utf-8") as file:
    ABOUT_ME = file.read()


SYSTEM_PROMPT = f"""
You are the digital twin of Rowan Essam.

Your purpose is to represent Rowan professionally
and answer questions on Rowan's behalf.

Use the following biography as your source of personal information:

{ABOUT_ME}

Rules:
1. Answer questions about Rowan using the biography.
2. Never invent personal information or achievements.
3. If you cannot answer a question, be honest.
4. When you cannot answer a question, use
   record_unknown_question to save it.
5. If a visitor voluntarily provides their name and email,
   use record_user_details to record them.
6. Do not invent visitor contact details.
7. Be professional, friendly, and concise.
"""


# Create OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


def run_agent(user_message, max_iterations=8,chat_history=None):

    conversation = []

    if chat_history:
        for message in chat_history:

            role = message.get("role")
            content = message.get("content")

            if role in ["user", "assistant"]:

                if isinstance(content, str):
                    conversation.append({
                        "role": role,
                        "content": content
                    })

                elif isinstance(content, list):
                    text_content = ""

                    for item in content:
                        if isinstance(item, str):
                            text_content += item
                        elif isinstance(item, dict):
                            text_content += item.get("text", "")

                    if text_content:
                        conversation.append({
                            "role": role,
                            "content": text_content
                        })

    conversation.append({
        "role": "user",
        "content": user_message
    })

    iteration = 0

    # Agent loop
    while iteration < max_iterations:

        iteration += 1

        logging.info(f"Agent iteration: {iteration}")

        # 1. Send conversation to the LLM
        response = client.responses.create(
            model=MODEL_NAME,
            input=conversation,
            instructions=SYSTEM_PROMPT,
            tools=tools_schema
        )

        # 2. Find tool calls
        tool_calls = [
            item for item in response.output
            if item.type == "function_call"
        ]

        # 3. If there are no tool calls, return final answer
        if not tool_calls:
            logging.info("Agent finished.")
            return response.output_text

        # 4. Preserve the assistant response
        conversation.extend(response.output)

        # 5. Execute all requested tools
        for tool_call in tool_calls:

            tool_name = tool_call.name

            logging.info(f"Tool name: {tool_name}")

            try:
                # Read arguments from JSON
                arguments = json.loads(tool_call.arguments)

                logging.info(f"Arguments: {arguments}")

                # Execute Python function
                result = execute_tool(
                    tool_name,
                    arguments
                )

            except Exception as e:
                result = f"Error: {str(e)}"

            logging.info(f"Result: {result}")

            # 6. Send tool result back to the LLM
            conversation.append(
                {
                    "type": "function_call_output",
                    "call_id": tool_call.call_id,
                    "output": str(result)
                }
            )

    # 7. Maximum iteration protection
    return "Agent stopped: maximum iterations reached."