import chromadb
from chromadb.utils import embedding_functions
import os
import shutil

MEMORIES_DIR = "saved_memories"

class MemoryManager:
    @staticmethod
    def list_databases():
        """List available memory databases."""
        if not os.path.exists(MEMORIES_DIR):
            os.makedirs(MEMORIES_DIR)
        return [d for d in os.listdir(MEMORIES_DIR) if os.path.isdir(os.path.join(MEMORIES_DIR, d))]

    @staticmethod
    def create_database(name):
        """Create a new empty database."""
        path = os.path.join(MEMORIES_DIR, name)
        if not os.path.exists(path):
            os.makedirs(path)
            return True, f"Created database '{name}'"
        return False, f"Database '{name}' already exists"

    @staticmethod
    def delete_database(name):
        """Delete a database."""
        path = os.path.join(MEMORIES_DIR, name)
        if os.path.exists(path):
            shutil.rmtree(path)
            return True, f"Deleted database '{name}'"
        return False, f"Database '{name}' not found"

    @staticmethod
    def copy_database(src_name, dest_name):
        """Copy a database."""
        src = os.path.join(MEMORIES_DIR, src_name)
        dest = os.path.join(MEMORIES_DIR, dest_name)
        if not os.path.exists(src):
            return False, f"Source '{src_name}' not found"
        if os.path.exists(dest):
            return False, f"Destination '{dest_name}' already exists"
        shutil.copytree(src, dest)
        return True, f"Copied '{src_name}' to '{dest_name}'"
    
    @staticmethod
    def rename_database(src_name, dest_name):
        """Rename a database."""
        src = os.path.join(MEMORIES_DIR, src_name)
        dest = os.path.join(MEMORIES_DIR, dest_name)
        if not os.path.exists(src):
            return False, f"Source '{src_name}' not found"
        if os.path.exists(dest):
            return False, f"Destination '{dest_name}' already exists"
        os.rename(src, dest)
        return True, f"Renamed '{src_name}' to '{dest_name}'"

class Memory:
    def __init__(self, db_name="default"):
        """
        Initialize ChromaDB client with persistence.
        Args:
            db_name (str): Name of the database folder within 'saved_memories'.
        """
        self.db_name = db_name
        self.persistence_path = os.path.join(MEMORIES_DIR, db_name)
        
        # Ensure directory exists (Chroma might create it, but good to be safe)
        os.makedirs(self.persistence_path, exist_ok=True)
        
        self.client = chromadb.PersistentClient(path=self.persistence_path)
        
        # We use a simple default embedding function (often all-MiniLM-L6-v2)
        # You can swap this for an Ollama embedding function if you want everything local,
        # but the default sentence-transformers is robust and easy.
        self.embedding_fn = embedding_functions.DefaultEmbeddingFunction()
        
        self.collection = self.client.get_or_create_collection(
            name="agent_conversations",
            embedding_function=self.embedding_fn
        )

    def add_memory(self, agent_name, content, metadata=None):
        """
        Add a memory to the database.
        
        Args:
            agent_name (str): Name of the agent speaking or experiencing this.
            content (str): The text content to store.
            metadata (dict): Additional info (timestamp, round, etc.)
        """
        if metadata is None:
            metadata = {}
        
        metadata["agent"] = agent_name
        
        # Add timestamp if not present
        import datetime
        if "timestamp" not in metadata:
            metadata["timestamp"] = datetime.datetime.now().isoformat()
        
        # Use a simple unique ID strategy (e.g., current count)
        # In a real app, use UUIDs.
        count = self.collection.count()
        unique_id = f"mem_{count}_{agent_name}"
        
        self.collection.add(
            documents=[content],
            metadatas=[metadata],
            ids=[unique_id]
        )
        print(f"[Memory] Stored for {agent_name} at {metadata['timestamp']}: {content[:30]}...")

    def retrieve_memory(self, query_text, n_results=3):
        """
        Retrieve relevant memories + random memories.
        Returns them sorted by timestamp (oldest to newest) to provide a timeline.
        
        Args:
            query_text (str): The text to search for releated memories.
            n_results (int): Number of relevant results to return (N).
                             We also fetch N/2 random results.
            
        Returns:
            list of strings (the documents), formatted with timestamps.
        """
        # 1. Get Top N Relevant
        results = self.collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        
        # We need to collect (document, metadata) pairs to sort them later
        retrieved_items = []
        
        if results and results['documents']:
            docs = results['documents'][0]
            metas = results['metadatas'][0]
            for i in range(len(docs)):
                retrieved_items.append({"doc": docs[i], "meta": metas[i]})

        # 2. Get N/2 Random
        import random
        n_random = int(n_results / 2)
        
        if n_random > 0:
            all_ids_res = self.collection.get(include=[]) # Get IDs only
            all_ids = all_ids_res['ids']
            
            if len(all_ids) > 0:
                k = min(n_random, len(all_ids))
                sampled_ids = random.sample(all_ids, k)
                
                if sampled_ids:
                    random_res = self.collection.get(ids=sampled_ids)
                    if random_res and random_res['documents']:
                        r_docs = random_res['documents']
                        r_metas = random_res['metadatas']
                        for i in range(len(r_docs)):
                            retrieved_items.append({"doc": r_docs[i], "meta": r_metas[i]})

        # 3. Deduplicate based on document content (or ID if we tracked it, but content is fine for now)
        unique_items = []
        seen_docs = set()
        
        for item in retrieved_items:
            if item['doc'] not in seen_docs:
                unique_items.append(item)
                seen_docs.add(item['doc'])
                
        # 4. Sort by Timestamp
        # Helper to parse timestamp safely
        def parse_ts(item):
            ts = item['meta'].get('timestamp', '')
            if not ts:
                return "" # No timestamp sorts to beginning
            return ts
            
        unique_items.sort(key=parse_ts)
        
        # 5. Format Output
        formatted_memories = []
        for item in unique_items:
            ts = item['meta'].get('timestamp', 'Unknown Time')
            # Format nicely if it's ISO
            try:
                import datetime
                dt = datetime.datetime.fromisoformat(ts)
                ts_str = dt.strftime("%Y-%m-%d %H:%M:%S")
            except:
                ts_str = ts
                
            formatted_memories.append(f"[{ts_str}] {item['doc']}")
            
        return formatted_memories

    def get_all_memories(self):
        """Debug helper to see what's in there"""
        # Chroma doesn't have a simple 'get_all' without a query or get by ids, 
        # but we can peek.
        return self.collection.peek()
