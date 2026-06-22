class MemoryManager:
    def __init__(self):
        # Mock connection to Pinecone / TimescaleDB
        self.vector_db = []
        self.time_series_db = []
        self.short_term_context = {}
        print("[Memory Manager] Initialized Knowledge Graph and Vector Databases.")
        
    def save_pattern(self, pattern: dict):
        self.vector_db.append(pattern)
        print(f"[Long-Term Memory] Saved pattern to Vector DB. Total patterns: {len(self.vector_db)}")
        
    def update_context(self, state: dict):
        self.short_term_context = state
        print("[Short-Term Memory] Context updated.")

# Global mock memory
memory = MemoryManager()
