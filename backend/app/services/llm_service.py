from langchain.chat_models import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.schema import HumanMessage
from app.config import settings

class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-3.5-turbo",
            temperature=0.7,
            openai_api_key=settings.OPENAI_API_KEY
        )
    
    async def summarize(self, text: str, max_length: int = 500) -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"Summarize the following research paper in {max_length} words or less. Focus on main contributions, methods, and results."),
            ("human", "{text}")
        ])
        chain = prompt | self.llm
        response = await chain.ainvoke({"text": text})
        return response.content
    
    async def generate_citation(self, paper: dict, format: str = "apa") -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", f"Generate a {format.upper()} citation for the following paper."),
            ("human", "Title: {title}\nAuthors: {authors}\nYear: {year}\nSource: {source}")
        ])
        chain = prompt | self.llm
        response = await chain.ainvoke({
            "title": paper.get("title", ""),
            "authors": ", ".join(paper.get("authors", ["Unknown"])),
            "year": paper.get("published", "n.d.")[:4] if paper.get("published") else "n.d.",
            "source": paper.get("source", "arXiv")
        })
        return response.content
    
    async def answer_question(self, context: str, question: str) -> str:
        prompt = ChatPromptTemplate.from_messages([
            ("system", "Answer the question based only on the provided research context. If the answer is not in the context, say 'I cannot find this information in the provided papers.'"),
            ("human", "Context:\n{context}\n\nQuestion: {question}")
        ])
        chain = prompt | self.llm
        response = await chain.ainvoke({"context": context, "question": question})
        return response.content