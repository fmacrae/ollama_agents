from agent import ChatAgent
from memory import Memory
import sys

def test_interaction():
    print("Initializing Memory...")
    mem = Memory(persistence_path="test_memory")
    
    print("Initializing Agents...")
    # Use a small model if possible, or expect it to fail if Ollama not running
    agent_a = ChatAgent("Alice", "llama3", "You are Alice.", mem)
    
    print("Testing Memory Add...")
    mem.add_memory("Alice", "I like apples.", {"test": True})
    
    print("Testing Memory Retrieve...")
    res = mem.retrieve_memory("apples")
    print(f"Retrieved: {res}")
    
    print("Testing Agent Respond (Mocking Ollama if needed, but let's try real first)...")
    try:
        # We might not have ollama running, so we wrap this
        response = agent_a.respond("Hello Alice!", [{"sender": "Bob", "message": "Hello Alice!"}])
        print(f"Agent Response: {response}")
    except Exception as e:
        print(f"Ollama interactions failed (expected if not running): {e}")

if __name__ == "__main__":
    test_interaction()
