from typing import Annotated
from typing_extensions import TypedDict
from langchain_core.messages import (HumanMessage, AIMessage, ToolMessage)
from langchain_anthropic import ChatAnthropic
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from tools import (calculator, write_file, read_file,
                   scrape_site, save_google_sheet, update_file,)
from config import ANTHROPIC_API_KEY, MODEL_NAME


class State(TypedDict):
    messages: Annotated[list, add_messages]


tools = [calculator, write_file, read_file,
         scrape_site, save_google_sheet, update_file,]
# return example here : {}
tool_map = {tool.name: tool for tool in tools}

llm = ChatAnthropic(model=MODEL_NAME, temperature=0.7,
                    max_tokens=1000, api_key=ANTHROPIC_API_KEY,).bind_tools(tools)


def chatbot(state: State):
    response = llm.invoke(state["messages"])
    return {"messages": [response]}


def execute_tools(state: State):
    ai_message: AIMessage = state["messages"][-1]
    outputs = []

    for tool_call in ai_message.tool_calls:
        tool = tool_map[tool_call["name"]]
        result = tool.invoke(tool_call["args"])
        outputs.append(
            ToolMessage(
                content=str(result),
                tool_call_id=tool_call["id"],
            )
        )

    return {"messages": outputs}


def router(state: State):
    last = state["messages"][-1]
    if isinstance(last, AIMessage) and last.tool_calls:
        return "tools"
    return END


builder = StateGraph(State)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", execute_tools)
builder.add_edge(START, "chatbot")
builder.add_conditional_edges(
    "chatbot",
    router,
    {
        "tools": "tools",
        END: END,
    },
)
builder.add_edge("tools", "chatbot")
graph = builder.compile()

while True:
    user = input("\nYou : ")
    if user == "exit":
        break
    result = graph.invoke(
        {
            "messages": [
                HumanMessage(user)
            ]
        }
    )
    print("\nAI :", result["messages"][-1].content)
