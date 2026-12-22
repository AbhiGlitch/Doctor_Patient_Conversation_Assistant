from typing import TypedDict, Annotated
from operator import add

from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver

from services.gemini_service import generate_response


# -------------------------------
# CONVERSATION STATE
# -------------------------------

class ConversationState(TypedDict):

    messages: Annotated[list, add]


# -------------------------------
# CHATBOT NODE
# -------------------------------

def chatbot_node(state: ConversationState):

    conversation_history = "\n".join(
        state["messages"]
    )

    ai_response = generate_response(
        conversation_history
    )

    return {
        "messages": [ai_response]
    }


# -------------------------------
# CREATE LANGGRAPH WORKFLOW
# -------------------------------

workflow = StateGraph(ConversationState)

workflow.add_node("chatbot", chatbot_node)

workflow.add_edge(START, "chatbot")

workflow.add_edge("chatbot", END)


# -------------------------------
# MEMORY
# -------------------------------

memory = InMemorySaver()

conversation_graph = workflow.compile(
    checkpointer=memory
)


# -------------------------------
# CHAT FUNCTION
# -------------------------------

def chat_with_memory(patient_message, thread_id):

    result = conversation_graph.invoke(
        {
            "messages": [
                f"Patient: {patient_message}"
            ]
        },
        config={
            "configurable": {
                "thread_id": thread_id
            }
        }
    )

    return result["messages"][-1]