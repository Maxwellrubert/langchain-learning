# from openai import OpenAI
# from azure.identity import DefaultAzureCredential, get_bearer_token_provider

# endpoint = "https://langchain-maxwellrubert-resource.services.ai.azure.com/openai/v1"
# deployment_name = "gpt-5-mini"
# token_provider = get_bearer_token_provider(DefaultAzureCredential(), "https://ai.azure.com/.default")

# client = OpenAI(
#     base_url=endpoint,
#     api_key=token_provider
# )

# response = client.responses.create(
#     model=deployment_name,
#     input="What is the capital of France?",
# )

# print(f"answer: {response.output[0]}")

#__________________________________________________#

# import os
# from openai import OpenAI

# # 1. Initialize the client pointing to your Microsoft Foundry endpoint
# client = OpenAI(
#     base_url="https://langchain-maxwellrubert-resource.services.ai.azure.com/openai/v1",
#     api_key= ''
# )

# DEPLOYMENT_NAME = "gpt-5-mini"  # Replace with your exact deployment name

# print("Memoryless Chatbot Ready! Type 'exit' or 'quit' to stop.\n")

# # 2. Loop for independent, memoryless questions
# while True:
#     user_input = input("You: ")
    
#     if user_input.strip().lower() in ["exit", "quit"]:
#         print("Goodbye!")
#         break
    
#     if not user_input.strip():
#         continue

#     try:
#         # Each call is completely independent (no chat history is saved or sent)
#         response = client.responses.create(
#             model=DEPLOYMENT_NAME,
#             instructions="You are a helpful, concise assistant.",
#             reasoning={"effort": "low"},
#             input=user_input,
#         )
        
#         print(f"\nBot: {response.output_text}\n")
        
#     except Exception as e:
#         print(f"\nError: {e}\n")

#________________________________________________________

# from tavily import TavilyClient

# tavily = TavilyClient(api_key='')

# # Search the web and get clean, LLM-ready results
# response = tavily.search(query="Who is Maxwell Rubert?")

# for result in response["results"]:
#     print(result["title"], "-", result["url"])
#     print(result["content"], "\n")

#_________________________________________________________

import os
from dotenv import load_dotenv
import json
from openai import OpenAI
from tavily import TavilyClient

load_dotenv()

OPENAI_API_KEY= os.getenv("OPENAI_API_KEY")
TAVILY_API_KEY= os.getenv("TAVILY_API_KEY")

# 1. Initialize OpenAI (Microsoft Foundry) and Tavily clients
client = OpenAI(
    base_url="https://langchain-maxwellrubert-resource.services.ai.azure.com/openai/v1",
    api_key= OPENAI_API_KEY
)
tavily = TavilyClient(api_key=TAVILY_API_KEY)

DEPLOYMENT_NAME = "gpt-5-mini"

# 2. Define the Tavily search tool so GPT-5-mini knows it can use it
tools = [
    {
        "type": "function",
        "name": "web_search",
        "description": "Search the live internet for current events, recent facts, or real-time information.",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to look up on the web.",
                }
            },
            "required": ["query"],
        },
    }
]

print("Memoryless Chatbot + Live Search Ready! Type 'exit' to stop.\n")

while True:
    user_input = input("You: ")

    if user_input.strip().lower() in ["exit", "quit"]:
        print("Goodbye!")
        break

    if not user_input.strip():
        continue

    try:
        # 3. First call: Send the question and let the model decide if it needs to search
        response = client.responses.create(
            model=DEPLOYMENT_NAME,
            instructions="You are a helpful assistant. Use the web_search tool when asked about current events or recent facts.",
            reasoning={"effort": "low"},
            input=user_input,
            tools=tools,
        )

        # 4. Check if the model requested a web search
        tool_calls = [item for item in response.output if item.type == "function_call"]

        if tool_calls:
            # Start a temporary list just for this single turn's tool execution
            turn_items = [
                {"role": "user", "content": user_input},
                *response.output,
            ]

            for call in tool_calls:
                args = json.loads(call.arguments)
                query = args["query"]
                print(f"[Searching Tavily for: '{query}'...]")

                # Run the actual Tavily search
                search_result = tavily.search(query=query, max_results=3)

                # Attach the search results back for the model to read
                turn_items.append(
                    {
                        "type": "function_call_output",
                        "call_id": call.call_id,
                        "output": json.dumps(search_result["results"]),
                    }
                )

            # 5. Second call: Send the search results back to get the final answer
            final_response = client.responses.create(
                model=DEPLOYMENT_NAME,
                instructions="Answer the user's question clearly using the search results provided.",
                reasoning={"effort": "low"},
                input=turn_items,
            )
            print(f"\nBot: {final_response.output_text}\n")

        else:
            # No search needed (e.g., "What is 2 + 2?")
            print(f"\nBot: {response.output_text}\n")

    except Exception as e:
        print(f"\nError: {e}\n")
