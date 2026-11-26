from harness.agent.graph import graph

config = {"configurable": {"thread_id": "test-runner-001"}}

# Provide answers
graph.update_state(config, {
    "answers": {
        "What specific criteria or metrics should be used to determine the health of the database and cache?": "For database: connection pool availability and query latency < 100ms. For cache: ping response and hit rate.",
        "What format should the health check response take for service status, version, and dependency health (e.g., JSON structure)?": "JSON with { status: 'healthy'|'degraded'|'unhealthy', version: string, dependencies: { db: {...}, cache: {...} } }",
        "Are there any specific error states or conditions that should be reflected in the health check response beyond just 'OK'?": "Yes: 'degraded' when one dependency is slow, 'unhealthy' when any dependency is down."
    }
})

# Resume
result = graph.invoke(None, config)

# Check what happened
if result.get("output"):
    print("=== PRD GENERATED ===")
    with open("output_prd.md", "w") as f:
        f.write(result["output"])
    print("Saved to output_prd.md")
elif result.get("questions"):
    unanswered = [q for q in result["questions"] if q not in result.get("answers", {})]
    if unanswered:
        print("=== FOLLOW-UP QUESTIONS ===")
        for q in unanswered:
            print(f"- {q}")
else:
    print("=== UNEXPECTED STATE ===")
    print(result)
