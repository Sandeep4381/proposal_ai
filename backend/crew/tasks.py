# backend/crew/tasks.py
from crewai import Task
from crew.analyzer_agent import analyzer_agent

# Define the analyze_task
analyze_task = Task(
    description="""
    Analyze the proposal text and return structured JSON with keys:
    {
      "Key Requirements": "...",
      "Project Scope": "...",
      "Important Deadlines": "...",
      "Evaluation Criteria": "...",
      "Gap Analysis": "..."
    }
    """,
    agent=analyzer_agent.agent,  # Use the underlying CrewAI agent instance
    expected_output="Structured JSON with proposal analysis"
)
