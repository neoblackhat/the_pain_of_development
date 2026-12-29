# Backend Craft Arena 🛠️

**[English](README.md) | [Русский](README.ru.md)**

> *Software engineering is a craft. You cannot learn woodworking by pressing a button on a CNC machine, and you cannot become a senior engineer just by prompting an AI.*

**Backend Craft Arena** is a language-agnostic collection of engineering quests designed to build real muscle memory in backend and systems programming. No high-level frameworks, no magic ORMs, and no comfortable cloud abstractions—just you, the standard library, raw sockets, disk I/O, and strict resource limits.

---

## 🎯 Why This Exists

Modern AI tools and heavy frameworks allow beginners to build CRUD apps in minutes. However, by skipping the foundational "pain," juniors miss out on understanding what actually happens under the hood:
* How TCP byte streams fragment and merge.
* Why reading a 5 GB file into memory triggers the Linux OOM Killer.
* How race conditions, deadlocks, and file descriptor leaks destroy production systems.
* How databases survive a sudden `kill -9` without corrupting data.

This repository brings back the **apprenticeship stage** of software craftsmanship.

---

## 📜 Rules of the Arena

1. **Zero Frameworks:** Use **only** your language's standard library (e.g., standard `socket`/`asyncio` in Python, `System.Net.Sockets`/`System.IO` in C#, `net`/`io` in Go). No Express, FastAPI, ASP.NET, Spring, or third-party protocol parsers.
2. **Language-Agnostic:** Solve the quests in Python, C#, Go, Rust, Java, or C++. The evaluation scripts test your application strictly as a **black box** over the network or filesystem.
3. **Spartan Resource Limits:** Every solution runs inside a Docker container restricted to **0.5 CPU and 64 MB RAM** (`docker-compose.yml`).
4. **The "Whiteboard" AI Rule:** You may use AI to understand concepts, read docs, or debug—never to copy-paste solutions. You haven't passed a quest until you can rewrite your solution from scratch and explain every single line.

---

## 🗺️ Roadmap & Quests

Each quest is structured into 4 escalating stages of pain: *Naive Implementation → Resource Limits → Concurrency → Chaos Engineering*.

### Module 1: Memory & Disk I/O
* **[01. Unkillable Key-Value Store](quests/01-mini-redis/README.md)** — Build a TCP key-value server with an Append-Only Log (AOF), compaction, and `SIGKILL` recovery.
* `02. 10GB Log Cruncher` *(Coming soon)* — Parse and aggregate massive files within a 32 MB RAM limit.
* `03. Custom LRU/LFU Cache` *(Coming soon)* — Implement thread-safe eviction policies, TTL, and cache stampede protection.

### Module 2: Networking & Protocols
* `04. Raw TCP Chat & Binary Protocol` *(Coming soon)* — Frame messages over raw sockets without losing packets.
* `05. HTTP/1.1 Server from Scratch` *(Coming soon)* — Parse headers, handle Keep-Alive, and stream static files.
* `06. Layer-7 Reverse Proxy` *(Coming soon)* — Implement Round-Robin load balancing, health checks, and timeouts.

### Module 3: Concurrency & Distributed Pain
* `07. Bounded Worker Pool` *(Coming soon)* — Handle task queues, backpressure, and graceful shutdowns.
* `08. Idempotent Payment Gateway` *(Coming soon)* — Prevent double-spending under network retries and concurrent requests.

---

## 🚀 How to Start

1. **Fork or clone** this repository:
   ```bash
   git clone https://github.com
   cd backend-craft-arena
   ```
2. Pick a quest in the `quests/` directory and read its `README.md`.
3. Create your own `Dockerfile` inside the quest folder and implement the solution in your preferred language.
4. Run your app inside the resource-constrained environment:
   ```bash
   docker compose up --build
   ```
5. Run the black-box chaos test runner against your container:
   ```bash
   python3 quests/01-mini-redis/test_runner.py
   ```

---

## 🤝 Contributing

Have a favorite production horror story or a tricky engineering bottleneck? Feel free to open a PR using [`TASK_TEMPLATE.md`](TASK_TEMPLATE.md) and add a new quest to the arena!

