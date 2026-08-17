from langchain_ollama import ChatOllama


llm = ChatOllama(
    model="llama3.1:8b",
    temperature=0
)


response = llm.invoke(
    "You are a grocery store business analyst. "
    "Say hello and confirm that you are ready to analyze grocery store data."
)


print("========================================")
print("LLM TEST")
print("========================================")
print(response.content)