from harness.agent.graph import graph

config = {"configurable": {"thread_id": "jira-789"}}

print("=== RUN 1: Starting workflow ===")
initial_state = {
    "workflow_id": "jira-789",
    "requirement": "Add a health check endpoint to the harness"
}

result = graph.invoke(initial_state, config)
print(f"\nQuestions: {result.get('questions', [])}")
print("\nWorkflow paused. Checkpoint saved to Postgres.")
print("Run test_run2.py to resume.")
