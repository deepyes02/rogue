"""Search tool using Tavily for the research subagent."""

import os
from langchain.tools import tool
from dotenv import load_dotenv

load_dotenv()


@tool
def search_web(query: str) -> str:
    """Search the web for information using Tavily. Use this for research, looking up docs, finding solutions, etc."""
    try:
        from tavily import TavilyClient

        api_key = os.getenv("TAVITY_SEARCH_API_KEY")
        if not api_key:
            return "Error: TAVITY_SEARCH_API_KEY not found in environment variables."

        client = TavilyClient(api_key=api_key)
        result = client.search(query=query, search_depth="advanced")
        results = result.get("results", [])

        if not results:
            return f"No results found for: {query}"

        output = []
        for i, r in enumerate(results[:5], 1):
            title = r.get("title", "No title")
            url = r.get("url", "")
            content = r.get("content", "No content")
            output.append(f"{i}. {title}\n   URL: {url}\n   {content[:500]}")

        return "\n\n".join(output)

    except ImportError:
        return "Error: tavily package is not installed. Run: pip install tavily-python"
    except Exception as e:
        return f"Error searching the web: {e}"
