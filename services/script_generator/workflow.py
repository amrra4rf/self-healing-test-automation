from langgraph.graph import StateGraph
from services.script_generator.nodes.execute_test import run_test_node
from services.script_generator.state import State
from langgraph.graph import StateGraph, START, END
import asyncio
from playwright.async_api import async_playwright
import json
from services.script_generator import tools
from langgraph.checkpoint.memory import MemorySaver
from services.script_generator.nodes.human import human_review_node
from services.script_generator.nodes.retry_node import retry_test_node
from langgraph.types import Command

def should_retry(state: State):

    if state["retry_decision"]:
        return "retry"

    return "end"



builder = StateGraph(State)

builder.add_node("run_test", run_test_node)
builder.add_node("human_review", human_review_node)
builder.add_node("retry_test", retry_test_node)

# Initial execution
builder.add_edge(START, "run_test")

# Ask human after initial execution
builder.add_edge("run_test", "human_review")

# Human decision
builder.add_conditional_edges(
    "human_review",
    should_retry,
    {
        "retry": "retry_test",
        "end": END
    }
)

# After retry, ask human again
builder.add_edge("retry_test", "human_review")


memory = MemorySaver()

test_graph = builder.compile(
    checkpointer=memory
)


# async def main():

#     test_case = """
#     Go to https://www.saucedemo.com
#     Click login as guest button and confirm login successful.
#     """

#     async with async_playwright() as pw:

#         browser = await pw.chromium.launch(headless=False)

#         page = await browser.new_page()
#         page.set_default_timeout(10000)

#         agentTools.page = page

#         try:

#             result = await asyncio.wait_for(
#                 test_graph.ainvoke(
#                     {
#                         "test_case": test_case,
#                         "report": None,
#                         "error": None
#                     },
#                     config={"recursion_limit": 30}
#                 ),
#                 timeout=180
#             )

#             print(json.dumps(result["report"], indent=2))

#         except asyncio.TimeoutError:

#             print(json.dumps({
#                 "passed": False,
#                 "reason": "Agent timed out"
#             }))

#         except Exception as e:

#             print(json.dumps({
#                 "passed": False,
#                 "reason": f"{type(e).__name__}: {e}"
#             }))

#         finally:
#             await browser.close()


# if __name__ == "__main__":
#     asyncio.run(main())



async def main():

    # test_case = """
    # Go to https://www.saucedemo.com
    # Click login as guest button and confirm login successful.
    # """
    test_case="""
    go to https://www.saucedemo.com login with username:standard_user password:secret_sauce and confirm login successfull
"""

    config = {
        "configurable": {
            "thread_id": "test-session-001"
        },
        "recursion_limit": 30
    }

    async with async_playwright() as pw:

        browser = await pw.chromium.launch(headless=False)
        page = await browser.new_page()

        page.set_default_timeout(10000)
        tools.page = page

        try:

            # Start graph
            result = await test_graph.ainvoke(
                {
                    "test_case": test_case,
                    "report": None,
                    "error": None,
                    "retry_decision": None,
                    "retry_count": 0
                },
                config=config
            )

            # Handle human interrupts
            while result.get("__interrupt__"):

                interrupt_data = result["__interrupt__"][0].value

                print("\n===== HUMAN REVIEW =====")
                print("Latest report:")
                print(json.dumps(
                    interrupt_data["report"],
                    indent=2
                ))

                answer = input(
                    "\nDo you want to retry? (yes/no): "
                ).strip().lower()

                decision = answer in ("yes", "y")

                # Resume graph with human decision
                result = await test_graph.ainvoke(
                    Command(resume=decision),
                    config=config
                )

            print("\n===== FINAL RESULT =====")
            print(json.dumps(result["report"], indent=2))
            print(result['retry_count'])

        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())