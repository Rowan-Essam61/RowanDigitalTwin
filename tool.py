from datetime import datetime
from zoneinfo import ZoneInfo
import ast
import operator
import requests
import os
import csv
from config import NTFY_TOPIC



# ==========================================
# PART 1: TOOL SCHEMAS
# ==========================================

tools_schema = [
    {
        "type": "function",
        "name": "get_time",
        "description": "Get the current time in a specified timezone.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "timezone": {
                    "type": "string",
                    "description": "Timezone such as Africa/Cairo"
                }
            },
            "required": ["timezone"],
            "additionalProperties": False
        }
    },

    {
        "type": "function",
        "name": "calculate",
        "description": "Calculate a mathematical expression safely.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "expression": {
                    "type": "string",
                    "description": "Mathematical expression such as 15 * 4"
                }
            },
            "required": ["expression"],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "record_user_details",
        "description": "Record a visitor's name and email address.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "email": {
                    "type": "string",
                    "description": "The visitor's email address."
                },
                "name": {
                    "type": "string",
                    "description": "The visitor's name."
                }
            },
            "required": ["email", "name"],
            "additionalProperties": False
        }
    },
    {
        "type": "function",
        "name": "record_unknown_question",
        "description": "Record a question that the digital twin cannot answer.",
        "strict": True,
        "parameters": {
            "type": "object",
            "properties": {
                "question": {
                    "type": "string",
                    "description": "The question the digital twin could not answer."
                }
            },
            "required": ["question"],
            "additionalProperties": False
        }
    }
]


# ==========================================
# PART 2: TOOL FUNCTIONS
# ==========================================


def get_time(timezone):
    current_time = datetime.now(ZoneInfo(timezone))

    return current_time.strftime("%Y-%m-%d %H:%M:%S")


# Allowed mathematical operators

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos
}


def calculate(expression):

    def evaluate(node):

        if isinstance(node, ast.Constant):
            if type(node.value) in (int, float):
                return node.value

            raise ValueError("Only numbers are allowed")

        elif isinstance(node, ast.BinOp):

            operator_type = type(node.op)

            if operator_type not in ALLOWED_OPERATORS:
                raise ValueError("Operator not allowed")

            left = evaluate(node.left)
            right = evaluate(node.right)

            return ALLOWED_OPERATORS[operator_type](left, right)

        elif isinstance(node, ast.UnaryOp):

            operator_type = type(node.op)

            if operator_type not in ALLOWED_OPERATORS:
                raise ValueError("Operator not allowed")

            return ALLOWED_OPERATORS[operator_type](
                evaluate(node.operand)
            )

        else:
            raise ValueError("Invalid expression")

    tree = ast.parse(expression, mode="eval")

    result = evaluate(tree.body)

    return result


def send_notification(message):
    if not NTFY_TOPIC:
        print("\n[Notification]")
        print(message)
        return

    try:
        response = requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=message.encode("utf-8"),
            headers={"Title": "Digital Twin Agent"},
            timeout=10
        )

        response.raise_for_status()
        print("Notification sent successfully!")

    except requests.RequestException as error:
        print(f"Notification failed: {error}")


def record_user_details(email, name):
    file_exists = os.path.exists("leads.csv")

    with open("leads.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow(["Name", "Email"])

        writer.writerow([name, email])

    send_notification("A visitor's contact details were recorded.")

    return "Thank you! Your contact details have been recorded."

def record_unknown_question(question):
    with open("unknown_questions.txt", "a", encoding="utf-8") as file:
        file.write(question + "\n")

    send_notification("The digital twin received a question it could not answer.")

    return "The question has been recorded. Thank you!"

# ==========================================
# SAFE TOOL DISPATCH
# ==========================================

DISPATCH = {
    "get_time": get_time,
    "calculate": calculate,
    "record_user_details": record_user_details,
    "record_unknown_question": record_unknown_question
}

def execute_tool(tool_name, arguments):

    if tool_name not in DISPATCH:
        return f"Error: Unknown tool '{tool_name}'"

    try:
        function = DISPATCH[tool_name]

        result = function(**arguments)

        return result

    except Exception as e:
        return f"Error executing tool: {str(e)}"