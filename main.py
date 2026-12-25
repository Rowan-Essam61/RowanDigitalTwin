from agent import run_agent

print("================================")
print("       WEEK 7 AI AGENT")
print("================================")

while True:

    user_message = input("\nYou: ")

    if user_message.lower() == "exit":
        print("Goodbye!")
        break

    response = run_agent(user_message)

    print("\nAgent:", response)