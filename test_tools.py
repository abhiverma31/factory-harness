from langchain_community.tools.file_management import ReadFileTool, ListDirectoryTool
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

tools = [ListDirectoryTool(), ReadFileTool()]
llm = ChatOpenAI(model="gpt-4o-mini")

system_prompt = """You are a code analysis agent. You have access to tools to explore the
filesystem.
When asked about a project, USE YOUR TOOLS to explore - don't ask the user for paths.
Start by listing the current directory to understand the project structure."""

agent = create_react_agent(llm, tools, prompt=system_prompt)

result = agent.invoke({"messages": [("user", "What dependencies does this project have?")]})
print(result["messages"][-1].content)