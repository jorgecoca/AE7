<p align = "center" draggable=”false” ><img src="https://github.com/AI-Maker-Space/LLM-Dev-101/assets/37101144/d1343317-fa2f-41e1-8af1-1dbb18399719" 
     width="200px"
     height="auto"/>
</p>

## <h1 align="center" id="heading">Session 14: Build & Serve Agentic Graphs with LangGraph</h1>

| 🤓 Pre-work | 📰 Session Sheet | ⏺️ Recording     | 🖼️ Slides        | 👨‍💻 Repo         | 📝 Homework      | 📁 Feedback       |
|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|:-----------------|
| – | – | – | – | You are here! | – | – |

# Build 🏗️

Run the repository and complete the following:

- 🤝 Breakout Room Part #1 — Building and serving your LangGraph Agent Graph
  - Task 1: Getting Dependencies & Environment
    - Configure `.env` (OpenAI, Tavily, optional LangSmith)
  - Task 2: Serve the Graph Locally
    - `uv run langgraph dev` (API on http://localhost:2024)
  - Task 3: Call the API
    - `uv run test_served_graph.py` (sync SDK example)
  - Task 4: Explore assistants (from `langgraph.json`)
    - `agent` → `simple_agent` (tool-using agent)
    - `agent_helpful` → `agent_with_helpfulness` (separate helpfulness node)

- 🤝 Breakout Room Part #2 — Using LangGraph Studio to visualize the graph
  - Task 1: Open Studio while the server is running
    - https://smith.langchain.com/studio?baseUrl=http://localhost:2024
  - Task 2: Visualize & Stream
    - Start a run and observe node-by-node updates
  - Task 3: Compare Flows
    - Contrast `agent` vs `agent_helpful` (tool calls vs helpfulness decision)

<details>
<summary>🚧 Advanced Build 🚧 (OPTIONAL - <i>open this section for the requirements</i>)</summary>

- Create and deploy a locally hosted MCP server with FastMCP.
- Extend your tools in `tools.py` to allow your LangGraph to consume the MCP Server.
</details>

# Ship 🚢

- Running local server (`langgraph dev`)
- Short demo showing both assistants responding

# Share 🚀
- Walk through your graph in Studio
- Share 3 lessons learned and 3 lessons not learned


#### ❓ Question:

What is the purpose of the `chunk_overlap` parameter when using `RecursiveCharacterTextSplitter` to prepare documents for RAG, and what trade-offs arise as you increase or decrease its value?

##### ✅ Answer

The `chunk_overlap` parameter in `RecursiveCharacterTextSplitter` controls how many characters from the end of one chunk are repeated at the start of the next when splitting text for Retrieval-Augmented Generation (RAG). Its purpose is to preserve context across chunk boundaries so that important information spanning two chunks isn’t lost during retrieval. 

Increasing `chunk_overla`p improves contextual continuity and can boost retrieval quality, especially when concepts or sentences cross chunk limits, but it also increases storage size, processing time, and potential redundancy in embeddings. Decreasing it reduces these costs and speeds up processing, but risks fragmenting context and lowering answer accuracy if critical information falls at chunk edges.

#### ❓ Question:

Your retriever is configured with `search_kwargs={"k": 5}`. How would adjusting `k` likely affect RAGAS metrics such as Context Precision and Context Recall in practice, and why?

##### ✅ Answer

In a retriever configured with `search_kwargs={"k": 5}`, the `k` value determines how many top-ranked chunks are returned for each query, directly impacting RAGAS metrics like Context Precision and Context Recall. Increasing `k` generally raises Context Recall because the model has more retrieved chunks to potentially include all relevant information, but it can lower Context Precision if the extra chunks contain more irrelevant or noisy content. 

Conversely, decreasing `k` may boost Context Precision by focusing on fewer, higher-confidence chunks, but it risks reducing Context Recall if important context is missed. The optimal `k` balances these trade-offs, depending on whether completeness or accuracy is more critical for the use case.

#### ❓ Question:

Compare the `agent` and `agent_helpful` assistants defined in `langgraph.json`. Where does the helpfulness evaluator fit in the graph, and under what condition should execution route back to the agent vs. terminate?

##### ✅ Answer

The helpfulness evaluator (`helpfulness_node`) is positioned after the agent completes its response (when no more tool calls are needed). It acts as a post-processing quality gate that:

1. Evaluates the final response against the initial query
2. Uses a separate model (gpt-4.1-mini) to determine if the response is "extremely helpful"
3. Returns a binary decision: 'Y' (helpful) or 'N' (not helpful)