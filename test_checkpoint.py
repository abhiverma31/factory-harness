from harness.agent.graph import graph

config = {"configurable": {"thread_id": "jira-456"}}

# === RUN 1: Start workflow ===
print("=== RUN 1: Starting workflow ===")
initial_state = {
    "workflow_id": "jira-456",
    "requirement": "Add a health check endpoint to the harness"
}

result = graph.invoke(initial_state, config)
print(f"\nQuestions: {result.get('questions', [])}")

# === RUN 2: Resume with answers ===
print("\n=== RUN 2: Resuming with answers ===")

# Simulate human answering all questions
questions = result.get("questions", [])
answers = {q: "Yes, standard implementation is fine." for q in questions}

graph.update_state(config, {"answers": answers})
result = graph.invoke(None, config)

print(f"\n=== FINAL OUTPUT ===\n{result.get('output', 'No output')}")

# Save PRD to file
with open("output_prd.md", "w") as f:
    f.write(result.get("output", "No output"))
print("\nSaved to output_prd.md")