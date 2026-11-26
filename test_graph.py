from harness.agent.graph import graph

initial_state = {
    'workflow_id': 'prd-generation',
    'requirement': 'Add shareable URLs with expiry',
    'findings': [],
    'questions': [],
    'answers': {
        'Placeholder: question generation not implemented yet': 'Some answer'
    },
    'output': ''
}

result = graph.invoke(initial_state)

print('=== Final State ===')
for key, value in result.items():
    print(f'{key}: {value}')