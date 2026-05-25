import arxiv
from typing import List
from app.models import Paper

class ArxivService:
    def search(self, query: str, max_results: int = 10) -> List[Paper]:
        client = arxiv.Client()
        search = arxiv.Search(
            query=query,
            max_results=max_results,
            sort_by=arxiv.SortCriterion.Relevance
        )
        papers = []
        for result in client.results(search):
            papers.append(Paper(
                id=result.entry_id,
                title=result.title,
                summary=result.summary,
                authors=[a.name for a in result.authors],
                published=result.published.isoformat() if result.published else None,
                pdf_url=result.pdf_url,
                source="arxiv"
            ))
        return papers