# backend/crew/manager.py
from crewai import Crew
from crew.tasks import analyze_task
from crew.analyzer_agent import AnalyzerAgent

# Initialize the analyzer agent instance
analyzer_agent = AnalyzerAgent()

def get_analyzer_crew():
    """
    Returns a Crew instance with the analyzer agent and its tasks.
    """
    crew = Crew(
        agents=[analyzer_agent.agent],  # Pass the underlying CrewAI agent
        tasks=[analyze_task],           # List of tasks to run
        verbose=True
    )
    return crew

def run_analyzer_crew(content, proposal_id):
    """
    Helper function to run the analyzer crew on given content.
    Can be called asynchronously.
    """
    crew = get_analyzer_crew()
    
    # Run tasks for each content block
    results = []
    for block in content:
        task_result = crew.run_task(analyze_task, input_text=block)
        results.append({
            "original": block,
            "analysis": task_result
        })
    
    # Save results back to Firestore
    from services.firebase_service import update_proposal_analysis
    update_proposal_analysis(proposal_id, results)
    
    return results
