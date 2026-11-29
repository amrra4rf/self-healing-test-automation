
from playwright.async_api import async_playwright
import asyncio
with open('services/scripts/SauceDemo guest login.txt','r')as f :
    script=f.read()

print(script)


async def run_playwright_script(script):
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



async def main():
    report=await run_playwright_script(script)
    print(report['passed'])
if __name__ == "__main__":
    asyncio.run(main())