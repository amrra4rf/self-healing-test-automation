
import asyncio

import json

import traceback
import re
from playwright.async_api import async_playwright, TimeoutError as PWTimeoutError


with open('services/scripts/Login success.txt','r')as f :
    script=f.read()

# print(script)

async def run_playwright_script(script, screenshot_path="failure.png", timeout_ms=5000):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        page = await browser.new_page()
        page.set_default_timeout(timeout_ms)  # fail fast instead of 30s

        namespace = {}
        script = script.replace("\\n", "\n")
        script_lines = script.splitlines()

        wrapped_script = (
            "async def run(page):\n" +
            "\n".join("    " + line for line in script_lines)
        )

        try:
            exec(compile(wrapped_script, "<generated_script>", "exec"), namespace)
            await namespace["run"](page)

            return {
                "passed": True,
                "url": page.url,
                "title": await page.title(),
                "result": namespace.get("result"),
            }

        except Exception as e:
            # Find the failing line inside the generated script
            failed_line_no, failed_line = None, None
            tb = e.__traceback__
            while tb:
                if tb.tb_frame.f_code.co_filename == "<generated_script>":
                    # -1 because of the "async def run" header line
                    failed_line_no = tb.tb_lineno - 1
                tb = tb.tb_next
            if failed_line_no and 0 < failed_line_no <= len(script_lines):
                failed_line = script_lines[failed_line_no - 1].strip()

            # Classify the error
            msg = str(e)
            if isinstance(e, PWTimeoutError):
                error_type = "LOCATOR_TIMEOUT"
                m = re.search(r'waiting for (.+)', msg)
                reason = f"Element not found or not actionable: {m.group(1) if m else 'unknown locator'}"
            elif "strict mode violation" in msg:
                error_type = "MULTIPLE_MATCHES"
                reason = "Locator matched more than one element"
            elif isinstance(e, SyntaxError):
                error_type = "SCRIPT_SYNTAX_ERROR"
                reason = msg
            else:
                error_type = type(e).__name__
                reason = msg

            # Capture evidence
            try:
                await page.screenshot(path=screenshot_path, full_page=True)
            except Exception:
                screenshot_path = None

            return {
                "passed": False,
                "error_type": error_type,
                "reason": reason,
                "failed_line_number": failed_line_no,
                "failed_line": failed_line,
                "full_error": msg,
                "url": page.url,
                "screenshot": screenshot_path,
                "page_snippet": (await page.content())[:2000],  # DOM context
                "traceback": traceback.format_exc(),
            }

        finally:
            await browser.close()




async def main():
    report = await run_playwright_script(script)

    print("\n" + "=" * 60)
    print("TEST RESULT:", "✅ PASSED" if report["passed"] else "❌ FAILED")
    print("=" * 60)

    if report["passed"]:
        print(f"URL    : {report['url']}")
        print(f"Title  : {report['title']}")
        print(f"Result : {report['result']}")
    else:
        print(f"Error type  : {report['error_type']}")
        print(f"Reason      : {report['reason']}")
        print(f"Failed line : #{report['failed_line_number']} -> {report['failed_line']}")
        print(f"URL         : {report['url']}")
        print(f"Screenshot  : {report['screenshot']}")
        print("\n--- Page snippet (first 500 chars) ---")
        print(report["page_snippet"][:500])
        # print("\n--- Traceback ---")
        # print(report["traceback"])

    print(report)


if __name__ == "__main__":
    asyncio.run(main())