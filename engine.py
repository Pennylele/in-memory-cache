import threading
import time
from typing import Dict, Any, Optional, Tuple
from structures import CacheNode, DoublyLinkedList

class LRUCacheEngine:
    def __init__(self, capacity: int = 1000):
        self.capacity: int = capacity
        
        # Core data structures working in tandem
        self._lookup_map: Dict[str, CacheNode] = {}
        self._ordering_list: DoublyLinkedList = DoublyLinkedList()
        
        # Concurrency protection lock
        self._lock = threading.Lock()
        
        # Operational Metrics tracking
        self.hits: int = 0
        self.misses: int = 0

        # Launch the Background Janitor Worker Daemon Thread
        self._janitor_active = True
        # The target argument tells the thread what code to run; Setting daemon=True marks this thread as a background utility thread.
        self._janitor_thread = threading.Thread(target=self._eviction_janitor, daemon=True)
        self._janitor_thread.start()

    def get(self, key: str) -> Optional[Any]:
        """Fetches a value from the cache, managing LRU recency or atomic on-demand eviction."""
        with self._lock:
            if key not in self._lookup_map:
                self.misses += 1
                return None
            
            node = self._lookup_map[key]
            
            # On-Demand Expiration Check (Lazy Eviction)
            if node.is_expired:
                self._evict_node_under_lock(node)
                self.misses += 1
                return None
            
            # Cache Hit: Move to head to renew its lease on life
            self._ordering_list.move_to_head(node)
            self.hits += 1
            return node.value

    def set(self, key: str, value: Any, ttl_seconds: Optional[float] = None) -> None:
        """Inserts or updates a key-value pair, enforcing capacity eviction if full."""
        with self._lock:
            # Case 1: Key already exists, perform an update in-place
            if key in self._lookup_map:
                node = self._lookup_map[key]
                node.value = value
                node.expires_at = (time.time() + ttl_seconds) if ttl_seconds else None
                self._ordering_list.move_to_head(node)
                return

            # Case 2: Brand new key. Check capacity restrictions first!
            if len(self._lookup_map) >= self.capacity:
                # Evict the oldest item (Least Recently Used) sitting at the tail
                oldest_node = self._ordering_list.pop_tail()
                if oldest_node:
                    del self._lookup_map[oldest_node.key]

            # Allocate and splice in the brand new memory node
            new_node = CacheNode(key=key, value=value, ttl_seconds=ttl_seconds)
            self._lookup_map[key] = new_node
            self._ordering_list.insert_at_head(new_node)

    def delete(self, key: str) -> bool:
        """Manually invalidates an entry out of the system."""
        with self._lock:
            if key in self._lookup_map:
                node = self._lookup_map[key]
                self._evict_node_under_lock(node)
                return True
            return False

    def get_stats(self) -> dict:
        """Returns systemic metrics for health checking monitors."""
        with self._lock:
            total_requests = self.hits + self.misses
            hit_rate = (self.hits / total_requests) if total_requests > 0 else 0.0
            return {
                "current_size": len(self._lookup_map),
                "max_capacity": self.capacity,
                "total_hits": self.hits,
                "total_misses": self.misses,
                "hit_rate_percentage": round(hit_rate * 100, 2)
            }

    def _evict_node_under_lock(self, node: CacheNode):
        """Internal worker function. MUST always be executed from inside an active lock context."""
        self._ordering_list.remove_node(node)
        if node.key in self._lookup_map:
            del self._lookup_map[node.key]

    def _eviction_janitor(self):
        """
        Background daemon thread engine. Periodically cleans up expired keys 
        to protect memory pools from leaking storage.
        """
        while self._janitor_active:
            # Sleep first to give the system space to process real API requests
            time.sleep(1.0)
            
            # Collect a static list of keys to inspect to avoid changing dict sizes during iteration
            with self._lock:
                all_nodes = list(self._lookup_map.values())
            
            # Evaluate timestamps outside of a heavy persistent global lock context 
            # to keep the cache engine highly responsive to incoming API lookups!
            for node in all_nodes:
                if node.is_expired:
                    with self._lock:
                        # Re-verify key existence to prevent double-eviction race conditions
                        if node.key in self._lookup_map and self._lookup_map[node.key].is_expired:
                            self._evict_node_under_lock(node)