
from services.script_generator.state import State
from playwright.async_api import async_playwright


with open("services/temp/samplescript.txt", "r") as f:
    SCRIPT = f.read()


async def execute_script(script):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()

        namespace = {}

        try:
            # Normalize escaped newlines
            script = script.replace("\\n", "\n")

            wrapped_script = (
                "async def run(page):\n" +
                "\n".join("    " + line for line in script.splitlines())
            )

            exec(wrapped_script, namespace)

            # Execute the generated Playwright script
            await namespace["run"](page)

            return {
                "passed": True,
                "url": page.url,
                "title": await page.title(),
                "result": namespace.get("result")
            }

        except Exception as e:
            return {
                "passed": False,
                "error": str(e),
                "url": page.url
            }

        finally:
            await browser.close()



async def retry_test_node(state: State):

    # Execute the test
    result = await execute_script(SCRIPT)

    # Get the existing report from the previous node
    existing_report = state.get("report", {})

    # Create the new attempt report
    attempt_report = {
        "attempt_number": state["retry_count"] + 1,
        "passed": result["passed"],
        # "execution_result": result
    }

    # Preserve the original JSON and append the new report
    updated_report = {
        **existing_report,
        "retry_reports": existing_report.get("retry_reports", []) + [
            attempt_report
        ]
    }

    return {
        "report": updated_report,
        "retry_count": state["retry_count"] + 1,
        "retry_decision": None
    }
