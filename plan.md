## LRU Cache Plan

### 1. Components
* Node: dataclass with key, value, ts_expires, prev, next
* DoublyLinkedList: head, tail, move_to_head(node), remove_tail()
* CacheEngine: dict[key, Node], lock, max_capacity

### 2. Concurrency & TTL Strategy
* Wrap all reads/writes in a standard `threading.Lock()` context block.
* Run a background daemon thread with a `while True:` loop and `time.sleep(1)` to sweep expired keys.

### 3. API Boundary Paths
* POST /api/cache -> payload: {key, value, ttl_seconds}
* GET /api/cache/{key} -> returns value or 404

# Project File Structure
lru_cache_project/
│
├── structures.py  # The low-level pointer mechanics (Node & DoublyLinkedList)
├── engine.py      # The thread-safe Quota/Cache Coordinator & Janitor Thread
├── main.py        # The FastAPI application web routing paths
└── test_main.py   # The concurrent transaction execution test suite