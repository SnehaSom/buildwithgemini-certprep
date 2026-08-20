# My agent: Certificate Fitment & Value Outcome Tool

**One-liner**: A conversational career & certification agent that helps professionals identify high-value tech certifications, locate proctored/self-paced exam options with real-time scheduling links, and match certification skills to actual open job opportunities using semantic search and value outcome analysis.

## Architecture & Requirements Summary

### 1. Certification Discovery & Hybrid Caching
- **Live Search First**: Agent performs web searches to find relevant certifications based on user's domain, technology of interest, total experience, relevant experience, and expected target role.
- **Firestore Attestation**: Once a certification recommendation is accepted by the user, the agent calculates a relevancy score and persists the certified item in Firestore for fast database retrieval in subsequent queries.
- **Exam Scheduling & Location Routing**: Identifies format (proctored vs. self-paced) and routes to official scheduling portals with user location context to access real-time test slots and booking links.

### 2. Semantic Job Matching & Value Outcome Analysis
- **Semantic Skill Value Matching**: Uses semantic evaluation (beyond simple keyword matching) to map the exact skills gained from a certification to current open job listings on live job portals.
- **Multi-Dimensional Value Outcome**:
  1. *Skill Gap Reduction*: Evaluates current experience against target role standards.
  2. *Market Demand*: Measures live open job availability requiring the certified skills.
  3. *Uplift Potential*: Analyzes salary ranges and career progression associated with the target job roles.

### 3. User Profile & Memory
- Maintains user profile (domain, tech stack, experience years, location, target roles, and saved/accepted certifications) across sessions using Vertex AI Memory Bank and user state.

### 4. Rich Agent-First UI (A2UI)
- Renders fitment scores, certification cards, exam format/slot booking links, and matching job listings as interactive A2UI cards and structured comparison tables.

---

## Tool Coverage

- **Memory**: Remembers user domain, technology stack, years of total/relevant experience, location, target job role, and previously accepted certifications across sessions.
- **Tools**:
  - `search_certifications`: Live web search for domain/tech certifications & proctored/self-paced details.
  - `save_accepted_certification`: Persists confirmed certification with relevancy score into Firestore.
  - `query_certification_database`: Reads previously attested certifications from Firestore.
  - `find_exam_slots`: Queries official booking portals and location-aware scheduling links.
  - `semantic_job_search`: Searches live job portals and computes semantic skill-to-job match scores.
  - `calculate_value_outcome`: Computes skill gap reduction, market demand, and compensation/role uplift.
- **Catalog/UI**: Interactive A2UI cards & comparison tables for Certifications, Booking Portals/Slots, and Job Listings.
- **Image gen**: n/a (Visual career path diagrams or badges can be generated if desired in stretch menu).
- **Sandbox**: Code execution sandbox for calculating fitment percentage and salary uplift distributions.

---

## Core Rails & Stretch Menu

- **Core rails (everyone)**: Memory (Vertex AI Memory Bank), Tools (Custom Python tools + Firestore), Evaluation, Deployment (Agent Runtime / Cloud Run), Frontend (FastAPI proxy + A2UI renderer).
- **My stretch menu (pick later)**: A2UI Rich Cards, Firestore caching, Semantic Job Search, Code Sandbox computation.
- **First eval question**: *"Given a Senior DevOps Engineer with 5 years of experience looking to move into Cloud Security Architecture in San Francisco, what are the top 3 certifications, their proctored exam options, and live job opportunities offering salary uplift for those certified skills?"*
