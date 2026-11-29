from langchain_core.tools import tool
from playwright.async_api import async_playwright
from langchain.agents.structured_output import ToolStrategy
import textwrap
import json
import contextlib
import io
import os
from pathlib import Path
page=None

@tool
async def inspect_page() -> str:
    """Inspect the current page. Returns the URL, title, visible text,
    and a list of interactive elements (links, buttons, inputs) with attributes.
    Always call this before deciding which selectors to use."""
    elements = await page.evaluate(
        """() => [...document.querySelectorAll(
            'a, button, input, select, textarea, [role=button]')]
            .filter(e => e.offsetParent !== null)
            .slice(0, 80)
            .map(e => ({
                tag: e.tagName.toLowerCase(),
                type: e.type || null,
                id: e.id || null,
                name: e.getAttribute('name'),
                placeholder: e.getAttribute('placeholder'),
                testid: e.getAttribute('data-test') || e.getAttribute('data-testid'),
                text: (e.innerText || e.value || '').trim().slice(0, 60),
            }))"""
    )
    body_text = (await page.inner_text("body"))[:1500]
    return json.dumps(
        {
            "url": page.url,
            "title": await page.title(),
            "visible_text": body_text,
            "elements": elements,
        },
        indent=1,
    )


@tool
async def run_playwright(code: str) -> str:
    """Execute async Python Playwright code on the live browser.
    A variable named `page` is already available, and you can use `await`
    directly (do NOT write async def or asyncio.run). Example:
        await page.goto("https://example.com")
        await page.fill("#user", "bob")
        await page.click("text=Login")
    To return a value, assign it to a variable called `result`.
    Returns captured prints, `result`, or the error message."""
    src = (
        "async def _run(page):\n"
        + textwrap.indent(code, "    ")
        + "\n    return locals().get('result')\n"
    )
    namespace = {}
    out = io.StringIO()
    try:
        exec(src, namespace)
        with contextlib.redirect_stdout(out):
            result = await namespace["_run"](page)
        return f"OK\n{out.getvalue()}\nresult={result}"
    except Exception as e:
        return f"ERROR: {type(e).__name__}: {e}"


SCREENSHOT_DIR = Path(__file__).resolve().parent / "screenshots"   # services/script_generator/screenshots


@tool
async def screenshot(name: str) -> str:
    """Take a full-page screenshot and save it in the screenshots directory.

    Args:
        name: Screenshot filename, e.g. page.png
    """
    SCREENSHOT_DIR.mkdir(parents=True, exist_ok=True)
    if not name.lower().endswith(".png"):
        name += ".png"
    path = SCREENSHOT_DIR / Path(name).name      # strip any folders the LLM might add
    await page.screenshot(path=str(path), full_page=True)
    return f"Screenshot saved: {path}"

# @tool
# def screenshot(name: str) -> str:
#     """
#     Take a full-page screenshot and save it in the screenshots directory.

#     Args:
#         name: Screenshot filename, e.g. page.png
#     """


#     os.makedirs("services/script_generator/screenshots", exist_ok=True)

#     page.screenshot(
#         path=f"screenshots/{name}",
#         full_page=True
#     )

#     return f"Screenshot saved: screenshots/{name}"