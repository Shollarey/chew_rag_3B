
from llama_index.llms.ollama import Ollama

llm = Ollama(
    model="qwen2.5:1.5b",
    request_timeout=600.0,
    context_window=2048,
    temperature=0.0,
    additional_kwargs={
        "num_predict": 256
    }
)

response = llm.complete(
    "What is 2 + 2?"
)

print("\nMODEL RESPONSE:\n")
print(response)
