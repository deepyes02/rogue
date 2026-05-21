import os
from utilities.load_model import load_model
from typing import Literal
from tavily import TavilyClient
from deepagents import create_deep_agent
import dotenv
dotenv.load_dotenv()
TAVITY_SEARCH_API_KEY = os.getenv("TAVITY_SEARCH_API_KEY")
tavily_client = TavilyClient(api_key=TAVITY_SEARCH_API_KEY)
llm = load_model() # llm loaded

##tavity search function
def internet_search(
    query: str,
    max_results: int = 5,
    topic: Literal["finance", "news", "general"] = "news",
    include_raw_content : bool = False
):
    """Run a web search"""
    return tavily_client.search(
        query, max_results=max_results, include_raw_content=include_raw_content, topic=topic
    )

### Create a deep agent
research_instructions = """You are an expert researcher. Your job is to conduct thorough research and then write a polished report.
You have access to an internet search tool as your primary means of gathering information.
## `internet_search`
Use this to run an internet search for a given query. You can specify the max number of results to return, the topic, and whether raw content should be included.
"""

agent = create_deep_agent(
    model = llm,
    system_prompt=research_instructions,
    tools=[internet_search]
)

result = agent.invoke({"messages": [{"role": "user", "content": "What are Hanami festivals in Japan.."}]})
# result = agent.invoke(HumanMessage(content="What is Digital Wallet Corporation?"))

# Print the agent's response
print(result["messages"][-1].content)