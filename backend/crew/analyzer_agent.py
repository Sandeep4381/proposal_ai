# backend/crew/analyzer_agent.py
from crewai import Agent
from services.llm_service import LLMService
from services.firebase_service import update_proposal_analysis
from datetime import datetime, timezone

llm = LLMService()

class AnalyzerAgent:
    def __init__(self):
        # Create CrewAI agent
        self.agent = Agent(
            role="Proposal Analyzer",
            goal="Extract key information from proposals into structured format",
            backstory="Specialist in analyzing project documents",
            llm=llm.run  # Pass the LLMService run method
        )

    def process_content(self, content, proposal_id=None):
        """
        content: list of text blocks or a single string
        proposal_id: Firestore document ID to save analysis
        """
        if isinstance(content, str):
            content = [content]

        analysis_results = []
        for block in content:
            # Run the CrewAI agent on each block
            result = self.agent.run(f"Analyze this proposal text:\n{block}")
            analysis_results.append({
                "original": block,
                "analysis": result
            })

        # Save analysis results in Firestore
        if proposal_id:
            update_proposal_analysis(proposal_id, analysis_results)

        return analysis_results
