import streamlit as st
import requests
import uuid
from datetime import datetime

# Configuration
API_URL = "http://localhost:8000/api"

# Initialize session state
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "papers" not in st.session_state:
    st.session_state.papers = []
if "messages" not in st.session_state:
    st.session_state.messages = []

st.set_page_config(page_title="AI Research Assistant", page_icon="📚", layout="wide")

# Sidebar
with st.sidebar:
    st.title("📚 Research Assistant")
    st.markdown("---")
    st.info(f"Session ID: `{st.session_state.session_id[:8]}...`")
    
    if st.button("🔄 New Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.papers = []
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.subheader("Features")
    st.markdown("""
    - 🔍 Search papers (arXiv)
    - 🤖 AI Crew Research (multi-agent)
    - 📝 Auto-summarization
    - 📖 Citation generator
    - 💬 Contextual Q&A
    """)

# Main area tabs
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Search Papers", "🤖 AI Crew Research", "💬 Chat with Context", "📖 Citation Generator"])

# ---------- Tab 1: Search ----------
with tab1:
    st.header("Search Research Papers")
    query = st.text_input("Enter research topic, title, or keywords")
    col1, col2 = st.columns([1, 5])
    with col1:
        max_results = st.number_input("Max results", min_value=1, max_value=50, value=10)
    
    if st.button("Search", type="primary", use_container_width=True):
        if query:
            with st.spinner("Searching arXiv..."):
                response = requests.post(f"{API_URL}/search", json={"query": query, "max_results": max_results})
                if response.status_code == 200:
                    data = response.json()
                    st.session_state.papers = data["papers"]
                    st.success(f"Found {len(st.session_state.papers)} papers")
                else:
                    st.error("Search failed")
    
    if st.session_state.papers:
        st.subheader("Results")
        for idx, paper in enumerate(st.session_state.papers):
            with st.expander(f"**{paper['title']}**", expanded=False):
                st.markdown(f"**Authors:** {', '.join(paper['authors'])}")
                st.markdown(f"**Published:** {paper['published'][:10] if paper['published'] else 'N/A'}")
                st.markdown(f"**Summary:** {paper['summary'][:500]}...")
                colA, colB, colC = st.columns(3)
                with colA:
                    if st.button(f"Summarize", key=f"sum_{idx}"):
                        with st.spinner("Generating summary..."):
                            resp = requests.post(f"{API_URL}/summarize", json={"content": paper['summary'], "title": paper['title']})
                            if resp.status_code == 200:
                                st.session_state.current_summary = resp.json()["summary"]
                                st.success("Summary generated! Check the chat or use citation tab.")
                with colB:
                    if st.button(f"Add to Chat Context", key=f"add_{idx}"):
                        with st.spinner("Adding to vector store..."):
                            resp = requests.post(f"{API_URL}/add-to-context", json={
                                "session_id": st.session_state.session_id,
                                "paper": paper,
                                "content": paper['summary']
                            })
                            if resp.status_code == 200:
                                st.success("Paper added! Now you can ask questions about it in the Chat tab.")
                with colC:
                    if st.button(f"Cite (APA)", key=f"cite_{idx}"):
                        with st.spinner("Generating citation..."):
                            resp = requests.post(f"{API_URL}/citation", json={"paper": paper, "format": "apa"})
                            if resp.status_code == 200:
                                st.code(resp.json()["citation"], language="text")

# ---------- Tab 2: AI Crew Research ----------
with tab2:
    st.header("🤖 Multi-Agent Research (CrewAI)")
    st.markdown("Our AI crew will search, analyze, and summarize papers for you.")
    crew_query = st.text_input("Research question or topic", key="crew_query")
    if st.button("Launch Research Crew", type="primary", use_container_width=True):
        if crew_query:
            with st.spinner("AI agents working on your research..."):
                response = requests.post(f"{API_URL}/research-crew", json={
                    "query": crew_query,
                    "session_id": st.session_state.session_id
                })
                if response.status_code == 200:
                    data = response.json()
                    st.success("Research completed!")
                    st.subheader("Crew Analysis")
                    st.markdown(data["result"]["analysis"])
                    # Optionally store papers from crew result (if returned)
                    if "papers" in data["result"]:
                        st.session_state.papers = data["result"]["papers"]
                else:
                    st.error("Crew execution failed")

# ---------- Tab 3: Chat with Context ----------
with tab3:
    st.header("💬 Ask Questions About Your Papers")
    st.markdown("Papers you've added to context will be used to answer your questions.")
    
    # Display chat history
    chat_container = st.container()
    with chat_container:
        for msg in st.session_state.messages:
            if msg["role"] == "user":
                st.chat_message("user").write(msg["content"])
            else:
                with st.chat_message("assistant"):
                    st.write(msg["content"])
                    if "context" in msg and msg["context"]:
                        with st.expander("Sources"):
                            for src in msg["context"]:
                                st.caption(f"📄 {src['title']} ({src['source']})")
    
    # Input for new message
    prompt = st.chat_input("Ask a question about your research papers...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.write(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = requests.post(f"{API_URL}/chat", json={
                    "message": prompt,
                    "session_id": st.session_state.session_id
                })
                if response.status_code == 200:
                    data = response.json()
                    answer = data["answer"]
                    st.write(answer)
                    if data.get("context"):
                        with st.expander("Sources"):
                            for src in data["context"]:
                                st.caption(f"📄 {src['title']} ({src['source']})")
                    st.session_state.messages.append({
                        "role": "assistant",
                        "content": answer,
                        "context": data.get("context", [])
                    })
                else:
                    st.error("Failed to get answer")

# ---------- Tab 4: Citation Generator ----------
with tab4:
    st.header("📖 Generate Academic Citations")
    if st.session_state.papers:
        selected_paper_title = st.selectbox("Select a paper", [p["title"] for p in st.session_state.papers])
        paper = next(p for p in st.session_state.papers if p["title"] == selected_paper_title)
        citation_format = st.selectbox("Citation style", ["apa", "mla", "chicago"])
        if st.button("Generate Citation"):
            with st.spinner("Generating..."):
                resp = requests.post(f"{API_URL}/citation", json={"paper": paper, "format": citation_format})
                if resp.status_code == 200:
                    st.code(resp.json()["citation"], language="text")
                    st.download_button(
                        label="Download Citation",
                        data=resp.json()["citation"],
                        file_name=f"citation_{paper['title'][:20]}.txt",
                        mime="text/plain"
                    )
                else:
                    st.error("Citation generation failed")
    else:
        st.info("No papers found. Please search for papers in the Search tab first.")