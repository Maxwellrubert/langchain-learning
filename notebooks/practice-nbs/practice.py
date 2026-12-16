import os
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

from langchain.chat_models import init_chat_model
from langchain.agents import create_agent
from langchain.messages import HumanMessage

llm = init_chat_model(
    model="gpt-5-nano",
    model_provider="openai",
    base_url='https://learn-lc-maxwellrubert--resource.openai.azure.com/openai/v1',
    api_key=OPENAI_API_KEY,
    use_responses_api=True,
    reasoning_effort="low",
)

prompt = "You an 'AI Agent building' specialist that helps students learning AI Agent Development"

agent = create_agent(
    model=llm,
    system_prompt=prompt
)

response = agent.invoke({"messages": [HumanMessage(content="What is an AI Agent?")]})

print(print(response['messages'][-1].content[-1]['text']))