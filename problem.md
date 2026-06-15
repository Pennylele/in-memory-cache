## 📋 Problem Statement: Distributed, TTL-Backed LRU Cache Server

Now, let's pivot to your next major coding milestone. This problem bridges low-level data structures with web infrastructure.

### Background

In high-volume application environments, databases frequently become performance bottlenecks. To alleviate read pressure and keep API latencies under a few milliseconds, systems utilize an intermediate **In-Memory Cache**. However, server memory is finite. If the cache grows unchecked, the application will run out of memory (OOM) and crash.

### The Task

Design and implement a self-contained, thread-safe In-Memory Cache application. Your engine must automatically evict data using a strict **Least Recently Used (LRU)** policy when it hits maximum capacity, and support an asynchronous **Time-To-Live (TTL)** expiration mechanism to purge stale records cleanly.

---

## 🔍 System Scope & Requirements

To replicate a 3-hour infrastructure engineering challenge, your application must fulfill three core architectural constraints:

### 1. The Core Cache Engine ($O(1)$ Performance)

Your storage engine cannot rely on a simple sequential array scan to find items, as lookups would degrade to $O(N)$. You must combine two distinct data structures to ensure all operations run in strict **Constant Time ($O(1)$)**:

* **A Hash Map (Dictionary):** For $O(1)$ key-based data lookups.
* **A Doubly Linked List:** To track access recency. The most recently accessed item sits at the `Head`, and the oldest item sits at the `Tail`.

Every time a key is read (`GET`) or updated (`SET`), its corresponding node must be atomically sliced out of its current position and moved to the `Head` of the list. If a `SET` operation pushes the cache past its maximum capacity ceiling, the node at the `Tail` must be instantly dropped from both the linked list and the map.

### 2. Time-To-Live (TTL) & Asynchronous Janitor Thread

Every entry added to the cache can include an optional expiration lifespan (e.g., `ttl_seconds=5`).

* If a client attempts to read a key that has bypassed its expiration timestamp, the system must treat it as a **Cache Miss**, evict the stale record immediately, and return a 404.
* To prevent expired keys that are never read from permanently clogging up memory, you must implement a background **Janitor Worker Thread**. This thread should periodically wake up (e.g., every 1 second), scan a sample of the cache state, safely purge expired entries, and go back to sleep.

### 3. Web API Layer & Concurrency Protection

Wrap your data structure inside a FastAPI server exposing three essential routes:

* **`POST /api/cache`:** Sets a key-value pair with an optional TTL.
* **`GET /api/cache/{key}`:** Retrieves the value if valid, updating its LRU position. Returns 404 if missing or expired.
* **`DELETE /api/cache/{key}`:** Manually invalidates and purges an item.

**Multi-Threaded Safety:** Because FastAPI processes requests concurrently across multiple worker threads, your core operations (pointer mutations, dictionary lookups, janitor deletions) must be wrapped inside a mutual exclusion lock (`threading.Lock`) to prevent race conditions or segmentation faults in your pointer links.

---

## 🗺️ Visualizing the Architecture

Before writing code, it's vital to see how these two data structures map to each other in memory:

Notice how the Hash Map doesn't point to raw string values—it points directly to the **Nodes** living inside the Doubly Linked List. This allows you to jump directly to a node in $O(1)$, unhook its pointers, and move it to the front of the line!

---

## 🛠️ Step 1: Your `PLAN.md` Scratchpad

To stay under the 15-minute blueprint rule we established, let's look at how you should frame your `PLAN.md` inside your IDE before coding:

This is your battle map for the system. Drop a message whenever you are ready, and we can start building out the low-level pointer mechanics (`structures.py`) for the Doubly Linked List!