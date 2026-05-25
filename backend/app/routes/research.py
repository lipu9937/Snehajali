from fastapi import APIRouter, HTTPException
from app.models import SearchRequest, SummarizeRequest, CitationRequest, ChatRequest, AddPaperRequest, CrewRequest
from app.services.arxiv_service import ArxivService
from app.services.llm_service import LLMService
from app.services.vector_store import VectorStoreService
from app.services.crew_service import CrewService
from app.memory.session_memory import SessionMemory

router = APIRouter(prefix="/api", tags=["research"])

arxiv_service = ArxivService()
llm_service = LLMService()
vector_store = VectorStoreService()
crew_service = CrewService()
memory = SessionMemory()

@router.post("/search")
async def search_papers(req: SearchRequest):
    papers = arxiv_service.search(req.query, req.max_results)
    return {"success": True, "papers": [p.dict() for p in papers]}

@router.post("/summarize")
async def summarize_paper(req: SummarizeRequest):
    summary = await llm_service.summarize(req.content)
    return {"success": True, "summary": summary, "title": req.title}

@router.post("/citation")
async def generate_citation(req: CitationRequest):
    citation = await llm_service.generate_citation(req.paper, req.format)
    return {"success": True, "citation": citation, "format": req.format}

@router.post("/chat")
async def chat(req: ChatRequest):
    # Retrieve relevant context from vector store
    context_docs = vector_store.similarity_search(req.session_id, req.message)
    context = "\n\n".join([d["content"] for d in context_docs])
    
    # Generate answer
    answer = await llm_service.answer_question(context, req.message)
    
    # Store in memory
    memory.add_message(req.session_id, "user", req.message)
    memory.add_message(req.session_id, "assistant", answer)
    
    return {
        "success": True,
        "answer": answer,
        "context": [{"title": d["metadata"]["title"], "source": d["metadata"]["source"]} for d in context_docs],
        "history": memory.get_history(req.session_id)
    }

@router.post("/add-to-context")
async def add_paper_to_context(req: AddPaperRequest):
    vector_store.add_documents(req.session_id, [{
        "content": req.content,
        "title": req.paper.get("title", "Unknown"),
        "source": req.paper.get("source", "arxiv")
    }])
    return {"success": True, "message": "Paper added to context"}

@router.post("/research-crew")
async def execute_research_crew(req: CrewRequest):
    result = await crew_service.execute_research(req.query)
    # Optionally add results to vector store for chat
    if "papers" in result:
        for paper in result["papers"]:
            vector_store.add_documents(req.session_id, [{
                "content": paper.get("summary", ""),
                "title": paper.get("title", ""),
                "source": "crew_search"
            }])
    return {"success": True, "result": result}