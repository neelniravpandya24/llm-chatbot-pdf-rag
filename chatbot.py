
from google import genai

client = genai.Client()

# Store conversation history
chat = client.chats.create(
    model="gemini-3.5-flash-lite"
)

print("\n===== MY AI CHATBOT =====")
print("Ask me anything!")
print("Type 'exit' to stop.\n")

while True:
    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("Chatbot: Goodbye!")
        break

    try:
        response = chat.send_message(user_message)
        print("\nGemini:", response.text, "\n")

    except Exception as e:
        print("Error:", e)
