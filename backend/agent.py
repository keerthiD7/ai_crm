from langgraph.graph import StateGraph
from typing import TypedDict
from db import SessionLocal, Interaction

# Define state
class State(TypedDict):
    text: str
    result: dict

# Tool 1: Process text (AI result will come from main.py)
def process_text(state: State):
    return state

# Tool 2: Log Interaction (save to DB)
def log_interaction(state: State):
    data = state["result"]

    db = SessionLocal()
    interaction = Interaction(
        hcp_name=data.get("hcp_name"),
        sentiment=data.get("sentiment"),
        summary=data.get("summary")
    )
    db.add(interaction)
    db.commit()
    db.close()

    return state

# Build graph
graph = StateGraph(State)

graph.add_node("process", process_text)
graph.add_node("log", log_interaction)

graph.set_entry_point("process")
graph.add_edge("process", "log")

app_graph = graph.compile()