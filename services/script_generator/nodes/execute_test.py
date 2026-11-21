import asyncio
import json 
from playwright.async_api import async_playwright
from services.script_generator.test_execution_agent import test_execution_agent
from services.script_generator import tools
from services.script_generator.state import State
import random




async def run_test(test_case: str) -> str:
    last = None
    async for chunk in test_execution_agent.astream(
        {"messages": [{"role": "user", "content": test_case}]},
        config={"recursion_limit": 30},
        stream_mode="values",
    ):
        last = chunk["messages"][-1]
        # live view of what the agent is doing
        calls = getattr(last, "tool_calls", None)
        if calls:
            for c in calls:
                print(f"[tool call] {c['name']}: {str(c['args'])[:200]}")
        elif last.type == "tool":
            print(f"[tool result] {str(last.content)[:200]}")

    content = last.content
    if isinstance(content, list):
        content = "".join(b.get("text", "") for b in content if isinstance(b, dict))
    return content




async def main():
   
    # global page
    # test_case = """
    # Go to https://www.saucedemo.com
    # Log in with username mohamed and password 1323333.
    # confirm login fails.
    # """
    test_case = """
    Go to https://www.saucedemo.com
    click login as guest button and confirm login successful
# """
#     test_case="""
# go http://localhost:8000/site2_shop.html 
# add item to cart and confirm cart quantity is correct.

# """
    # test_case = """
    # Go to https://automationexercise.com/
    # register new user with random info and insure the account created.
    # """
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        page = await browser.new_page()
        page.set_default_timeout(10000)
        tools.page=page
        try:
            raw = await asyncio.wait_for(run_test(test_case), timeout=180)
            report = json.loads(raw)
            print(json.dumps(report, indent=2))
            # save_case(test_case, report["test_case"])
        except asyncio.TimeoutError:
            print(json.dumps({"passed": False, "reason": "Agent timed out"}))
        except Exception as e:
            print(json.dumps({"passed": False, "reason": f"{type(e).__name__}: {e}"}))
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())



async def run_test_node(state: State) -> dict:

    last = None

    async for chunk in test_execution_agent.astream(
        {
            "messages": [
                {
                    "role": "user",
                    "content": state["test_case"]
                }
            ]
        },
        config={"recursion_limit": 30},
        stream_mode="values",
    ):

        last = chunk["messages"][-1]

        # Live view of what the agent is doing
        calls = getattr(last, "tool_calls", None)

        if calls:
            for c in calls:
                print(
                    f"[tool call] {c['name']}: "
                    f"{str(c['args'])[:200]}"
                )

        elif last.type == "tool":
            print(f"[tool result] {str(last.content)[:200]}")

    content = last.content

    if isinstance(content, list):
        content = "".join(
            b.get("text", "")
            for b in content
            if isinstance(b, dict)
        )

    report = json.loads(content)

    return {
        "report": report,
        "error": None,
        'retry_count':state['retry_count']+1
    }