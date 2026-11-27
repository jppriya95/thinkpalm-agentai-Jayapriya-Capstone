# CBU TAAS End-to-End Agentic QA Pipeline
**Walkthrough Demo:** [Watch Loom Walkthrough (<= 5 min)] (https://www.loom.com/share/b68112bdd4054cb39b1f5e6a32b42214)

- **Name:** Jayapriya
- **Track:** Agentic AI Engineering
- **Lab Name:** Capstone — CBU TAAS Multi-Agent Testing Pipeline
- **What It Does:** Automates telecom test generation and defect-driven coverage gap closure for CBU TAAS microservices (Billing CDR, VoIP SIP, IoT eSIM Provisioning) using two collaborating LangGraph agents, three custom telecom tools, and persistent short/long-term test memory.

---

## Architecture

```mermaid
flowchart LR
    LTM[(Long-Term Memory\nPrior Test Runs JSON)] <-->|Read / Commit| N1[1. Tool & Memory Context]
    T1[Custom Tools:\nAPI Pinger + Log Parser] --> N1
    N1 --> A1[2. Agent 1:\nTest-Generation Agent]
    A1 -->|Draft Pytest Suite| A2[3. Agent 2:\nCoverage-Gap Agent]
    A2 -->|Missing Edge Cases & Risk Audit| A1R[4. Agent 1:\nGap-Closed Refinement]
    A1R --> T2[5. Custom Tool:\nLive Pytest Runner]
    T2 --> LTM
