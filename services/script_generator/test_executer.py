import asyncio
import json 
from playwright.async_api import async_playwright
from services.script_generator.test_execution_agent import test_execution_agent
from services.script_generator import tools


import random

# TEST_CASE="""
#     Go to https://www.saucedemo.com
#     click login as guest button and confirm login successful

# """

TEST_CASE="""
    Go to http://localhost:8000/login.html
    click login confirm login successfull.

"""

async def execute_test(test_case: str | None = None, timeout: int = 180) -> dict:
    async with async_playwright() as pw:
        browser = await pw.chromium.launch(headless=False)
        page = await browser.new_page()
        page.set_default_timeout(10000)
        tools.page = page

        async def run_agent() -> str:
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
                content = "".join(
                    b.get("text", "") for b in content if isinstance(b, dict)
                )
            return content

        try:
            raw = await asyncio.wait_for(run_agent(), timeout=timeout)
            report = json.loads(raw)
        except asyncio.TimeoutError:
            report = {"passed": False, "reason": "Agent timed out"}
        except Exception as e:
            report = {"passed": False, "reason": f"{type(e).__name__}: {e}"}
        finally:
            await browser.close()

    print(json.dumps(report, indent=2))
    with open(f'services/scripts/{report['test_case']}.txt','w')as f:
        f.write(report['script'])
    return report


async def main():
    await execute_test(TEST_CASE)

if __name__ == "__main__":
    asyncio.run(main())

