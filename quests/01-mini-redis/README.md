# Quest 01: Unkillable Key-Value Store

**[English](README.md) | [Русский](README.ru.md)**

## Context & Goal
Your task is to build a networked Key-Value server (a simplified Redis clone) that stores `key-value` pairs in memory and persists them to disk so data survives restarts and sudden crashes.

## Hard Constraints (Rules of the Game)
1. **No Frameworks or External Libraries:** Use only your language's standard library (e.g., `System.Net.Sockets`, `System.IO` in C#; `socket`, `asyncio`, `threading` in Python).
2. **No Pre-built Serialization Formats:** JSON, XML, Protobuf, and Pickle are forbidden. Use the plain-text line-based protocol described below.
3. **Environment Limits:** Your server will run inside a Docker container restricted to **0.5 CPU and 64 MB RAM**.

---

## Protocol (Contract)
The server listens on TCP port `6379`. Clients communicate line by line (every command ends with `\n`).

Supported commands:
* `SET <key> <value>\n` — Store a value (keys and values are strings without spaces). Response: `OK\n`
* `GET <key>\n` — Retrieve a value by key. Response: `<value>\n` if found, or `NOT_FOUND\n` if missing.
* `DEL <key>\n` — Delete a key. Response: `OK\n`

If an unknown or malformed command arrives, the server responds with `ERROR\n` without dropping the connection or crashing.

---

## Stages of Pain

### Stage 1: Naive TCP Server
Build a server that accepts a single client and handles `SET`, `GET`, and `DEL` in memory (using a standard `Dictionary` / `dict`).
* **The Pain:** Realizing that TCP is a stream of bytes, not messages. A single `read()` call might deliver half a command or three commands glued together.

### Stage 2: Concurrency (500 Simultaneous Clients)
500 clients connect concurrently and aggressively read/write the same keys.
* **The Pain:** Data races and deadlocks. In C#, you'll deal with `lock`, `ReaderWriterLockSlim`, or `ConcurrentDictionary`. In Python, you'll learn how not to block the event loop or how to synchronize threads properly.

### Stage 3: Persistence (Surviving Restarts)
Data must be persisted to disk in a file named `data.db`. On startup, the server reads this file and restores its state.
* **The Trap:** Rewriting the entire file on every `SET` will kill disk I/O and tank performance at 10,000 records.
* **The Solution:** Use an **Append-Only Log (AOF)**—append every mutating command (`SET` / `DEL`) to the end of the file.

### Stage 4: Chaos Engineering (`kill -9` & OOM)
1. While actively writing 10,000 keys, your server process is forcefully killed (`SIGKILL`). On the next boot, `data.db` may contain a truncated, half-written line at the very end. Your server must safely ignore the corrupted tail, recover all intact records, and resume normal operation.
2. Write 50,000 keys and overwrite them 10 times. `data.db` will bloat even though the number of unique keys is small. Implement a background `COMPACT\n` command that shrinks the file on disk without blocking incoming clients (and without exceeding the **64 MB RAM** limit!).

---

## Self-Review Checklist
Once your code is ready, answer these questions without Googling:
1. What happens if a client opens a TCP connection, sends half of a command (`SET key1 `), and goes silent for 5 minutes? Does it block other clients?
2. Does calling `file.Write()` in your language guarantee that bytes physically reached the disk, or are they still sitting in the OS page cache? (Look up `fsync` / `Flush(true)`).
3. How did you protect `data.db` during `COMPACT` if a new `SET` request arrived mid-compaction?
