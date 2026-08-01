
## Ideas of MAS architecture by Les Gasser to start with

Based on Les Gasser's foundational contributions to Distributed Artificial Intelligence (DAI) and Multi-Agent Systems (MAS), here are five suggested alternatives for your reimplementation experiment. Each focuses on a specific architectural "forgotten solution" he pioneered that addresses a common pain point in modern LLM agent development.

### 1. The MACE Architecture (1987)

**Focus:** Solving the "Scaling and Context Chaos" problem.

* **The XXX Architecture:** **MACE** (Multi-Agent Computing Environment).
* **The Authors:** Les Gasser, Carl Braganza, and Nava Herman.
* **The Experiment:** Reimplementing MACE’s **"Acquaintance Lists"** and **"Linguistic Boundaries."** In 1987, MACE solved coordination by having agents maintain a model of who knows what (acquaintances) rather than broadcasting to everyone.
* **The Question:** Does an LLM-based system perform better when agents are "socially bounded" by MACE-style acquaintance models, or is a "flat" shared-memory swarm actually more efficient?

### 2. The PALADIN Intentional Model (1988)

**Focus:** Solving the "Agents arguing with no goal" problem.

* **The XXX Architecture:** **PALADIN** (Reflexive Intentional Agents).
* **The Authors:** Les Gasser and Jacques Ferber.
* **The Experiment:** Applying Gasser’s **"Intentional Model of Communications"** based on Speech Act Theory. This uses a reflexive layer where actors reason about their own competencies and explain their behavior before executing.
* **The Question:** Does adding a "reflexive" PALADIN layer to an LLM loop prevent the "meaningless debate" failure mode common in AutoGPT-style systems, and does it improve "contextual faithfulness"?

**User comment**: I like this one.

### 3. Network Coherence / Organizational Structure (1987)

**Focus:** Solving the "Hallucinatory Drift" problem.

* **The XXX Architecture:** **Organizational Structure for Network Coherence**.
* **The Author:** Les Gasser (specifically his paper *"Coherent Cooperation Among Communicating Problem Solvers"*).
* **The Experiment:** Implementing a **"Strategic Plan"** as a long-term framework that restricts the range of options available to local agent decision-making.
* **The Question:** Is a system more reliable when an LLM is constrained by a Gasser-style "organizational regime," or do these classical constraints kill the emergent reasoning of modern transformer models?

### 4. Computational Organization Theory (1999)

**Focus:** Solving the "Bottleneck/Single Point of Failure" problem.

* **The XXX Architecture:** **Computational Organization Theory** (COT).
* **The Authors:** Les Gasser and Kathleen Carley.
* **The Experiment:** Applying the **"Structural Interference"** mitigation patterns from COT. This looks at how organizations act as "intelligent information processors" and how "receiver-bias" or "Point of Origin Curation" can reclaim "cognitive slack".
* **The Question:** Can we quantify the "Information Bottleneck" in an LLM swarm using COT principles, and does "de-centralizing" the orchestrator improve the system's resilience to API failures?

### 5. Open Information Systems Semantics (1991)

**Focus:** Solving the "Context Coherence in Open Worlds" problem.

* **The XXX Architecture:** **Open Systems Semantics**.
* **The Author:** Les Gasser (specifically his paper *"Social Conceptions of Knowledge and Action"*).
* **The Experiment:** Testing **"System Commitments"** as the basis for joint activity. Instead of prompt-chaining, agents must agree on processing logic and data semantics through explicit "Trials of Strength".
* **The Question:** Does grounding LLM agents in Gasser’s "social intelligence" model—where knowledge is viewed as a social agreement rather than static retrieval—make multi-agent collaboration more robust in unpredictable environments?
