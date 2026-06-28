from typing import Annotated
from typing_extensions import TypedDict
from langchain_core.messages import HumanMessage
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
from langgraph.prebuilt import tools_condition
from tools import calculator, write_file, read_file, scrape_site, save_google_sheet, update_file
from config import ANTHROPIC_API_KEY, MODEL_NAME


class State(TypedDict):
    messages: Annotated[list, add_messages]


tools = [
    update_file,
    calculator,
    write_file,
    read_file,
    scrape_site,
    save_google_sheet,
]

llm = ChatAnthropic(model=MODEL_NAME, temperature=0.7, max_tokens=1000,
                    api_key=ANTHROPIC_API_KEY
                    )

llm = llm.bind_tools(tools)


def chatbot(state: State):

    response = llm.invoke(state["messages"])

    return {
        "messages": [response]
    }


builder = StateGraph(State)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))
builder.add_edge(START, "chatbot")
builder.add_conditional_edges(
    "chatbot",
    tools_condition,
)
builder.add_edge("tools", "chatbot")
graph = builder.compile()

while True:
    user = input("\nYou : ")
    if user == "exit":
        break
    result = graph.invoke({
        "messages": [
            HumanMessage(user)
        ]
    })
    print("\nAI :", result["messages"][-1].content)
