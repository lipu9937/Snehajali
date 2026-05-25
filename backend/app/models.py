from pydantic import BaseModel
from typing import List, Optional, Dict, Any

class SearchRequest(BaseModel):
    query: str
    max_results: int = 10

class Paper(BaseModel):
    id: str
    title: str
    summary: str
    authors: List[str]
    published: Optional[str]
    pdf_url: Optional[str]
    source: str = "arxiv"

class SummarizeRequest(BaseModel):
    content: str
    title: str

class CitationRequest(BaseModel):
    paper: Dict[str, Any]
    format: str = "apa"

class ChatRequest(BaseModel):
    message: str
    session_id: str

class AddPaperRequest(BaseModel):
    session_id: str
    paper: Dict[str, Any]
    content: str

class CrewRequest(BaseModel):
    query: str
    session_id: str