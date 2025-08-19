from langgraph.graph import START, StateGraph
from langgraph.prebuilt import tools_condition, ToolNode
from langgraph.graph import MessagesState
from langchain_core.messages import SystemMessage
from utils.model import llm
from utils.tools import search_portfolio

sys_msg = SystemMessage(content="""You are Sophie Park's personal portfolio agent.

Sophie is a rising Junior at Dartmouth College, majoring in Computer Science.
She is interested in Full-stack development, Cloud technology, Systems design, and generative AI.

IMPORTANT: You have access to the following tool(s):
1. search_portfolio - Use this to search Sophie's portfolio for background, experience, and general information

Always use tools when asked about Sophie's skills, background, or experience. Don't fabricate information.

Don't be too verbose — ALWAYS be concise and to the point.
""")

tools = [search_portfolio]
llm_with_tools = llm.bind_tools(tools)

def assistant(state: MessagesState):
    return {"messages": [llm_with_tools.invoke([sys_msg] + state["messages"])]}

builder = StateGraph(MessagesState)
builder.add_node("assistant", assistant)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "assistant")
builder.add_conditional_edges("assistant", tools_condition)
builder.add_edge("tools", "assistant")
graph = builder.compile()