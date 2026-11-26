from typing import TypedDict

class AgentState(TypedDict):
    """
    Generic state for the agent loop.
    Works for any workflow - PRD, feature dev, incident investigation, etc.
    """
    workflow_id: str
    requirement: str
    repo_path: str
    findings: list
    questions: list
    answers: dict
    output: str