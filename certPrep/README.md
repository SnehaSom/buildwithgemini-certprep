# Certificate Fitment & Value Outcome Tool 🎓

> **One-liner**: A conversational career & certification agent that helps professionals identify high-value tech certifications, locate proctored/self-paced exam options with real-time scheduling links, and match certification skills to actual open job opportunities using semantic search and value outcome analysis.

![Demo](./demo.gif)

---

## 🌟 Key Features

- **Certification Discovery & Hybrid Caching**:
  - **Live Web Search**: Dynamically searches for top-tier certifications based on the user's domain, technology stack, experience level, and target role.
  - **Firestore Attestation**: Persists confirmed and accepted certification recommendations along with relevancy scores into Google Cloud Firestore for instant retrieval across sessions.

- **Exam Scheduling & Portal Routing**:
  - Automatically identifies whether an exam is proctored or self-paced.
  - Location-aware routing to official exam scheduling portals with real-time test slot options.

- **Semantic Job Matching & Value Outcome Analysis**:
  - **Skill Gap Reduction**: Measures user experience against target role standards.
  - **Market Demand**: Evaluates live open job availability requiring certified skills.
  - **Salary Uplift Potential**: Analyzes compensation benchmarks and career progression associated with target job roles.

- **Cross-Session User Memory**:
  - Automatically remembers user profiles (domain, tech stack, total/relevant years of experience, location, target roles, and saved certifications) across conversations.

- **Agent-First Rich UI (A2UI)**:
  - Renders fitment scores, certification cards, exam scheduling links, and job listings as interactive A2UI cards and structured comparison tables.

- **Digital Certification Badge Generation**:
  - Generates custom digital certification badges for earned or target certifications using Google Imagen 3.

---

## 🛠️ Google Cloud Tools & Architecture

| Google Cloud Tool | Description / Implementation |
| --- | --- |
| **Vertex AI Memory Bank** | Manages long-term cross-session memory, retaining user domain, experience, location, and target roles. |
| **Google Cloud Firestore** | Stores and retrieves accepted certification attestations and fitment relevancy scores. |
| **Google Cloud Storage (GCS)** | Houses digital certification badge assets and generated media artifacts. |
| **Vertex AI RAG Engine** | Grounds agent responses with certification syllabi, exam guides, and role standards. |
| **Imagen 3 Image Generation** | Generates digital certification badges dynamically on demand. |
| **Agent-First UI (A2UI v0.8)** | Renders rich cards, lists, and tables via the A2UI protocol. |
| **Agent Runtime / Reasoning Engine** | Serverless hosting of the ADK agent on Google Agent Engine. |
| **Google Cloud Run** | Hosts the lightweight FastAPI proxy frontend (`certprep-frontend`). |

---

## 🚀 Getting Started

### Local Development

1. **Agent Playground (ADK Web)**:
   ```bash
   uv run adk web --port 8000 --allow_origins "*" --reload_agents ./app
   ```

2. **Custom Chat UI Frontend**:
   ```bash
   cd frontend
   AGENT_ENGINE_RESOURCE_NAME="projects/858414546891/locations/us-east1/reasoningEngines/6851048156579233792" AGENT_DIRECTORY="app" PORT=8080 uv run python main.py
   ```
   Access locally at `http://localhost:8080`.

---

## 🌐 Production Deployment

- **Live Frontend**: [https://certprep-frontend-858414546891.us-east1.run.app](https://certprep-frontend-858414546891.us-east1.run.app)
- **Deployed Agent Runtime Resource**: `projects/858414546891/locations/us-east1/reasoningEngines/6851048156579233792`
