from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from langgraph.checkpoint.postgres import PostgresSaver

from harness.agent.state import AgentState
from harness.agent.nodes import clone_repo, explore_repo, generate_questions, generate_output

def should_continue(state: AgentState) -> str:
       """
       Decide next step based on state.
       Returns the name of the next node.
       """
       questions = state.get("questions", [])
       answers = state.get("answers", {})

       # Check if there are unanswered questions
       unanswered = [q for q in questions if q not in answers]
       print(f"Unanswered questions: {unanswered}")

       if unanswered:
           return "wait_for_human"
       else:
           return "generate_output"


def wait_for_human(state: AgentState) -> dict:
       """
       Placeholder node for human interaction.
       In reality, this is where we pause and wait.
       """
       return {}  # No state changes, just a pause point

# 1. Create a graph with our state type
workflow = StateGraph(AgentState)

# 2. Add nodes
workflow.add_node("clone_repo", clone_repo)
workflow.add_node("explore_repo", explore_repo)
workflow.add_node("generate_questions", generate_questions)
workflow.add_node("wait_for_human", wait_for_human)
workflow.add_node("generate_output", generate_output)

# 3. Add edges (connections between nodes)
workflow.add_edge("clone_repo", "explore_repo")
workflow.add_edge("explore_repo", "generate_questions")

# Conditional edge: after questions, decide what's next
workflow.add_conditional_edges(
       "generate_questions",    # From this node
       should_continue,         # Use this function to decide
       {
           "wait_for_human": "wait_for_human",
           "generate_output": "generate_output"
       }
   )

workflow.add_edge("wait_for_human", "generate_questions")  # After human answers, go back to generate questions
workflow.add_edge("generate_output", END)

# 4. Set the entry point
workflow.set_entry_point("clone_repo")

# 5. Compile the graph with checkpointing
# # Local (now)
# memory = MemorySaver()
# graph = workflow.compile(
#        checkpointer=memory,
#        interrupt_before=["wait_for_human"]
#    )

import os

# Use DynamoDB for AWS, PostgreSQL for local
CHECKPOINTS_TABLE = os.environ.get("CHECKPOINTS_TABLE")

if CHECKPOINTS_TABLE:
    # AWS - use DynamoDB
    from langgraph_checkpoint_aws import DynamoDBSaver
    checkpointer = DynamoDBSaver(
        table_name=CHECKPOINTS_TABLE,
        region_name=os.environ.get("AWS_REGION", "us-east-1")
    )
else:
    # Local - use PostgreSQL
    import psycopg
    from psycopg.rows import dict_row
    from langgraph.checkpoint.postgres import PostgresSaver
    
    DB_HOST = os.environ.get("DB_HOST", "localhost:5432")
    DB_NAME = os.environ.get("DB_NAME", "factory")
    DB_USER = os.environ.get("DB_USER", "factory")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "factory")
    DB_URI = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}/{DB_NAME}"
    
    conn = psycopg.connect(DB_URI, autocommit=True, row_factory=dict_row)
    checkpointer = PostgresSaver(conn)
    checkpointer.setup()

graph = workflow.compile(
    checkpointer=checkpointer,
    interrupt_before=["wait_for_human"]
)