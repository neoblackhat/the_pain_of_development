# Quest [XX]: [Quest Title]

**[English](README.md) | [Русский](README.ru.md)**

## Context & Goal
[1–2 paragraphs: What real-world engineering problem are we solving, and why do modern frameworks hide its complexity?]

## Hard Constraints (Rules of the Game)
1. **Zero Magic:** Use **only** your language's standard library (no web frameworks, ORMs, pre-built DB clients, or third-party parsers).
2. **Resource Limits:** The application runs inside a Docker container restricted to **[0.5 CPU / 64 MB RAM]**.
3. **No Blind Generation:** Write all code yourself. If you use AI for hints, you must be able to explain every single line and rewrite it from scratch without looking.

---

## Contract (Input & Output)
* **Interface:** [e.g., TCP port 8080 / HTTP / stdin to stdout / File `data.bin`]
* **Request / Input Format:**
  ```text
  [Example of incoming message or file structure]
  ```
* **Response / Output Format:**
  ```text
  [Example of expected response or output]
  ```
* **Error Handling:** [How the app should react to malformed input, dropped connections, or permission errors—golden rule: never crash with an unhandled exception.]

---

## Stages of Pain

### Stage 1: Naive Implementation (Happy Path)
[Build a basic version that works for a single user and clean input.]
* **Focus:** [What to pay attention to, e.g., byte stream parsing or basic data structures.]

### Stage 2: Resource Limits (Memory / CPU)
[Escalate conditions: input file grows to 10 GB under a 64 MB RAM limit, or load spikes to 1,000 RPS.]
* **The Pain:** [Why the Stage 1 solution dies with OOM or hangs here, and what to explore: buffering, streaming, algorithmic complexity.]

### Stage 3: Concurrency & Race Conditions
[500 clients hit the system simultaneously, or parallel workers run concurrently.]
* **The Pain:** [Data races, deadlocks, file descriptor/socket exhaustion.]

### Stage 4: Chaos Engineering (Fault Tolerance)
[Sudden `kill -9` mid-write, network drop mid-packet, corrupted input data.]
* **The Pain:** [Atomic operations, idempotency, proper resource cleanup (Graceful Shutdown).]

---

## Self-Review Checklist
Answer these questions after finishing your code without Googling:
1. [Question about memory or disk bottlenecks]
2. [Question about behavior during network failures or timeouts]
3. [Question about bottlenecks when scaling 10x]
