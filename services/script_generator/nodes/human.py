from services.script_generator.state import State
from langgraph.types import interrupt

async def human_review_node(state: State):

    decision = interrupt({
        "type": "human_review",
        "question": "Do you want to retry this test?",
        "report": state["report"],
        "retry_count": state["retry_count"]
    })

    return {
        "retry_decision": decision
    }