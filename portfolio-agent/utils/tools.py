from langchain_core.messages import BaseMessage
from langchain_core.tools import tool
from utils.vectorstore import get_vectorstore
from utils.model import llm
from utils.cache import cache
from pydantic import BaseModel, Field

class ResponseFormatter(BaseModel):
    """Always use this tool to structure your response to the user."""
    answer: str = Field(description="The answer to the user's question")

structured_llm = llm.bind_tools([ResponseFormatter])


@tool
def search_portfolio(question: str) -> str:
    """
    Search Sophie's portfolio information to find relevant details about her background, skills, and experience.
    Use this tool when asked about Sophie's background, experience, projects, or any specific information about her.
    :param question: The question or topic to search for
    :return: Relevant information from Sophie's portfolio
    """
    try:
        # Check cache first
        cached_response = cache.get(question)
        if cached_response:
            return cached_response
        
        # Try different search strategies
        vectorstore = get_vectorstore()
        results = vectorstore.search(question, k=5)

        if results:
            # Extract relevant content from search results
            relevant_content = []
            for doc in results:
                if hasattr(doc, 'page_content'):
                    relevant_content.append(doc.page_content)
            
            # Create a focused prompt for direct answers
            prompt = f"""Answer this question about Sophie's portfolio in ONE concise paragraph: {question}

            Available information:
            {chr(10).join(relevant_content)}
            
            Rules:
            - Give only ONE direct answer
            - Do not repeat information
            - Do not explain your reasoning
            - Keep it under 100 words
            - Focus only on what was asked"""
            
            response = llm.invoke(prompt)
            return response.content
        else:
            return "I couldn't find specific information about that in Sophie's portfolio. Let me use other available tools to help you."

    except Exception as e:
        return f"Error searching portfolio: {str(e)}"


