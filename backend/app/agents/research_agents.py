from crewai import Agent, Task, Crew
from langchain.tools import tool
from langchain_community.tools import GoogleSerperRun
from app.services.arxiv_service import ArxivService

arxiv_service = ArxivService()

@tool
def search_arxiv(query: str) -> str:
    """Search arXiv for research papers related to the query."""
    papers = arxiv_service.search(query, max_results=5)
    return "\n\n".join([f"Title: {p.title}\nSummary: {p.summary}\nAuthors: {', '.join(p.authors)}" for p in papers])

class ResearchAgents:
    @staticmethod
    def create_crew():
        researcher = Agent(
            role="Senior Research Analyst",
            goal="Find relevant academic papers and extract key insights",
            backstory="Expert in literature review and academic database search",
            tools=[search_arxiv],
            verbose=True,
            allow_delegation=False
        )
        
        summarizer = Agent(
            role="Research Summarizer",
            goal="Create concise, informative summaries of research papers",
            backstory="Skilled at extracting core contributions and findings",
            verbose=True,
            allow_delegation=False
        )
        
        task_search = Task(
            description="Search for papers related to: {query}. Return at least 5 relevant papers with titles, authors, and summaries.",
            agent=researcher,
            expected_output="List of papers with metadata"
        )
        
        task_summarize = Task(
            description="Summarize the key findings from the search results. Highlight methodologies, results, and implications.",
            agent=summarizer,
            expected_output="Comprehensive summary of research landscape",
            context=[task_search]
        )
        
        crew = Crew(
            agents=[researcher, summarizer],
            tasks=[task_search, task_summarize],
            verbose=True
        )
        return crew