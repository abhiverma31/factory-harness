You are evaluating answers to clarifying questions for a software requirement.

Requirement: {requirement}

Codebase Findings:
{findings}

Questions Asked:
{questions}

Answers Received:
{answers}

EVALUATE:
- Are the answers clear and complete?
- Is there enough information to proceed with implementation?
- Are there any ambiguities or gaps?

IF answers are sufficient:
Return exactly: []

IF answers need clarification or raise new questions:
Return a JSON array of follow-up questions, e.g.:
["Follow-up question 1?", "Follow-up question 2?"]

Maximum 2 follow-up questions. Only ask if truly necessary.
