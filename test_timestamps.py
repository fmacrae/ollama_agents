from memory import Memory
import time

# Initialize memory
mem = Memory(persistence_path="test_memory_ts")

# Add some memories with a small delay to ensure different timestamps
print("Adding memories...")
mem.add_memory("Alice", "I love apples.")
time.sleep(1.1)
mem.add_memory("Alice", "Bananas are okay too.")
time.sleep(1.1)
mem.add_memory("Bob", "I hate fruit.")
time.sleep(1.1)
mem.add_memory("Alice", "But cherries are the best.")

print("\nRetrieving memories for 'fruit'...")
# Retrieve
results = mem.retrieve_memory("fruit", n_results=4)

print("\nResults:")
for r in results:
    print(r)

# Check if sorted
# We expect them to be in chronological order
print("\nVerifying order...")
# Extract timestamps from the string "[YYYY-MM-DD HH:MM:SS] content"
import re
timestamps = []
pool = []
for r in results:
    match = re.search(r"\[(.*?)\]", r)
    if match:
        timestamps.append(match.group(1))
        pool.append(r)

if timestamps == sorted(timestamps):
    print("SUCCESS: Memories are sorted by timestamp.")
else:
    print("FAILURE: Memories are NOT sorted.")
    print("Got:", timestamps)
