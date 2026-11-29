from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
from services.script_generator.tools import inspect_page , run_playwright,screenshot
load_dotenv()

llm=ChatOpenAI(
    model='gpt-6-luna'
)

with open('services/script_generator/system_prompt.txt','r')as f:
    SYSTEM_PROMPT=f.read()

test_execution_agent=create_agent(
    model=llm,
    tools=[inspect_page,run_playwright,screenshot],
    system_prompt=SYSTEM_PROMPT
)

