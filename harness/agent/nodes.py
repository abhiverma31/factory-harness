from pathlib import Path

from langchain_openai import ChatOpenAI
from langchain_community.tools.file_management import ReadFileTool, ListDirectoryTool
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool

from harness.agent.state import AgentState

# Custom grep tool
@tool
def search_code(pattern: str, path: str = ".") -> str:
    """Search for a pattern in files using grep."""
    import subprocess
    result = subprocess.run(["grep", "-rn", pattern, path], capture_output=True, text=True)
    return result.stdout or "No matches found"

# LLM and tools for exploration
llm = ChatOpenAI(model="gpt-4o-mini")
tools = [ListDirectoryTool(), ReadFileTool(), search_code]

# System prompt for exploration
explore_prompt = (Path(__file__).parent.parent.parent / "prompts" / "explore_repo.md").read_text()

# Create the exploration agent
explore_agent = create_react_agent(llm, tools, prompt=explore_prompt)

def clone_repo(state: AgentState) -> dict:
       """
       Clone the target repo for exploration.
       """
       import shutil
       import subprocess

       workflow_id = state["workflow_id"]

       # Read target repo from config
       import configparser
       config = configparser.ConfigParser()
       config.read(Path(__file__).parent.parent.parent / "harness.ini")
       target_repo = config.get("target", "repo")
       base_branch = config.get("target", "branch", fallback="main")

       # Clone to temp directory
       workspace = Path("/tmp/factory-harness") / workflow_id
       repo_path = workspace / "repo"

       if workspace.exists():
           shutil.rmtree(workspace)

       workspace.mkdir(parents=True, exist_ok=True)
       repo_url = f"https://github.com/{target_repo}.git"

       subprocess.run(
           ["git", "clone", "--branch", base_branch, "--single-branch", repo_url,
   str(repo_path)],
           check=True
       )

       print(f"Cloned {target_repo} to {repo_path}")
       return {"repo_path": str(repo_path)}

def explore_repo(state: AgentState) -> dict:
       """
       Explore the codebase to understand its structure.
       Returns findings about the repo.
       """
       requirement = state["requirement"]
       repo_path = state["repo_path"]

       # Ask the agent to explore based on the requirement
       message = f"Analyze the codebase at {repo_path} for the following requirement:{requirement}"
       result = explore_agent.invoke({"messages": [("user", message)]})

       # Extract the final response
       findings = result["messages"][-1].content

       print(f"Exploration findings: {findings}")
       return {"findings": [findings]}


def generate_questions(state: AgentState) -> dict:
    """
    Based on findings and requirement, generate clarifying questions.
    """
    import json

    requirement = state["requirement"]
    findings = state.get("findings", [])
    existing_questions = state.get("questions", [])
    answers = state.get("answers", {})

    if answers:
           prompt_template = (Path(__file__).parent.parent.parent / "prompts" /
   "evaluate_answers.md").read_text()
           message = prompt_template.format(
               requirement=requirement,
               findings=findings,
               questions=existing_questions,
               answers=answers
           )
    else:
           # First time - generate initial questions
           prompt_template = (Path(__file__).parent.parent.parent / "prompts" /
   "generate_questions.md").read_text()
           message = prompt_template.format(requirement=requirement, findings=findings)

    response = llm.invoke(message)

    # Parse JSON response - strip markdown code fences if present
    content = response.content.strip()
    if content.startswith("```"):
        content = content.split("\n", 1)[1]  # Remove first line (```json)
        content = content.rsplit("```", 1)[0]  # Remove last ```
    
    try:
        questions = json.loads(content)
    except json.JSONDecodeError:
        questions = [content]
    
    print(f"Generated questions: {questions}")
    if questions:
        return {"questions": questions}
    else:
        return {}  # Keep existing questions in state
    

def generate_output(state: AgentState) -> dict:
    """
    Generate the final output (PRD, code plan, etc.) based on
    requirement, findings, and answers.
    """
    requirement = state["requirement"]
    findings = state.get("findings", [])
    questions = state.get("questions", [])
    answers = state.get("answers", {})

    # Format Q&A pairs
    qa_pairs = "\n".join([f"Q: {q}\nA: {answers.get(q, 'Not answered')}" for q in questions])

    # Load prompt template
    prompt_template = (Path(__file__).parent.parent.parent / "prompts" / "generate_prd.md").read_text()

    # Fill in placeholders
    message = prompt_template.format(
        requirement=requirement,
        findings=findings,
        qa_pairs=qa_pairs
    )

    response = llm.invoke(message)
    output = response.content

    print(f"Generated output:\n{output}")
    return {"output": output}
