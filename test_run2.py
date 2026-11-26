from harness.agent.graph import graph

config = {"configurable": {"thread_id": "jira-789"}}

print("=== RUN 2: Resuming workflow ===")

# Get current state from checkpoint
state = graph.get_state(config)
questions = state.values.get("questions", [])
print(f"Questions from checkpoint: {questions}")

# Simulate answers
answers = {q: "Yes, standard implementation is fine." for q in questions}

graph.update_state(config, {"answers": answers})
result = graph.invoke(None, config)

print(f"\n=== FINAL OUTPUT ===\n{result.get('output', 'No output')}")
