from app.agents.research_agents import ResearchAgents

class CrewService:
    async def execute_research(self, query: str):
        crew = ResearchAgents.create_crew()
        result = crew.kickoff(inputs={"query": query})
        return {
            "query": query,
            "analysis": result,
            "timestamp": str(datetime.now())
        }