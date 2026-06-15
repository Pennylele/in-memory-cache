from typing import Optional, Any
import time

class CacheNode:
    """A structural memory container holding the data payload and pointer references."""
    def __init__(self, key: str, value: Any, ttl_seconds: Optional[float] = None):
        self.key: str = key
        self.value: Any = value
        
        # Calculate the absolute unix epoch timestamp when this node expires
        self.expires_at: Optional[float] = (time.time() + ttl_seconds) if ttl_seconds else None
        
        # Pointers to neighbor nodes in memory
        self.prev: Optional['CacheNode'] = None
        self.next: Optional['CacheNode'] = None

    @property
    def is_expired(self) -> bool:
        """Determines if the node has outlived its allowed lifespan."""
        if self.expires_at is None:
            return False
        return time.time() > self.expires_at


class DoublyLinkedList:
    """
    A sequence tracker optimized for O(1) removals and head-insertions.
    Utilizes dummy bounds (sentinel nodes) to eliminate repetitive edge-case boundary checks.
    """
    def __init__(self):
        # Initialize invisible boundary buffers to make pointer logic robust
        # __HEAD_SENTINEL__ is used in production for easier debugging.
        self.head = CacheNode(key="__HEAD_SENTINEL__", value=None)
        self.tail = CacheNode(key="__TAIL_SENTINEL__", value=None)
        
        # Bind the boundaries together initially
        self.head.next = self.tail
        self.tail.prev = self.head

    def insert_at_head(self, node: CacheNode):
        """Adds a brand new node to the absolute front of the tracking order."""
        first_real_node = self.head.next
        assert first_real_node is not None
        
        # Link new node to boundaries
        node.prev = self.head
        node.next = first_real_node
        
        # Splice the new node securely into the chain
        self.head.next = node
        first_real_node.prev = node

    def remove_node(self, node: CacheNode):
        """Unlinks an existing node from its current position in memory."""
        previous_neighbor = node.prev
        next_neighbor = node.next
        
        # Bridge the neighbors directly across, cutting out the target node entirely
        if previous_neighbor:
            previous_neighbor.next = next_neighbor
        if next_neighbor:
            next_neighbor.prev = previous_neighbor

    def move_to_head(self, node: CacheNode):
        """Freshens a node's recency status by moving it to the front of the list."""
        self.remove_node(node)
        self.insert_at_head(node)

    def pop_tail(self) -> Optional[CacheNode]:
        """Identifies and cuts out the oldest node in the system (the LRU element)."""
        oldest_node = self.tail.prev
        assert oldest_node is not None
        
        # If the tail's previous element is the head, the list is completely empty
        if oldest_node == self.head:
            return None
            
        self.remove_node(oldest_node)
        return oldest_node