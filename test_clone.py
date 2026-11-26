from harness.agent.nodes import clone_repo, explore_repo

state = {
    "workflow_id": "test-123",
    "requirement": "Add a notification retry mechanism"
}

# Step 1: Clone
result = clone_repo(state)
print(f"Cloned to: {result['repo_path']}")

# Step 2: Explore (merge repo_path into state)
state["repo_path"] = result["repo_path"]
result = explore_repo(state)
print(f"\nFindings: {result['findings']}")