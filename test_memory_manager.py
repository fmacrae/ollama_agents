from memory import MemoryManager, MEMORIES_DIR
import os
import shutil

# Clean up
if os.path.exists(MEMORIES_DIR):
    shutil.rmtree(MEMORIES_DIR)

print("Testing MemoryManager...")

# 1. List (should be empty or create default)
dbs = MemoryManager.list_databases()
print("Databases:", dbs)
assert len(dbs) == 0 or (len(dbs) == 1 and dbs[0] == 'default') # list_dbs might create dir but not default db unless app logic runs

# 2. Create
success, msg = MemoryManager.create_database("test_db_1")
print(msg)
assert success
assert os.path.exists(os.path.join(MEMORIES_DIR, "test_db_1"))

# 3. Create duplicate
success, msg = MemoryManager.create_database("test_db_1")
print(msg)
assert not success

# 4. Copy
success, msg = MemoryManager.copy_database("test_db_1", "test_db_copy")
print(msg)
assert success
assert os.path.exists(os.path.join(MEMORIES_DIR, "test_db_copy"))

# 5. Rename
success, msg = MemoryManager.rename_database("test_db_copy", "test_db_renamed")
print(msg)
assert success
assert not os.path.exists(os.path.join(MEMORIES_DIR, "test_db_copy"))
assert os.path.exists(os.path.join(MEMORIES_DIR, "test_db_renamed"))

# 6. Delete
success, msg = MemoryManager.delete_database("test_db_renamed")
print(msg)
assert success
assert not os.path.exists(os.path.join(MEMORIES_DIR, "test_db_renamed"))

print("SUCCESS: MemoryManager tests passed.")
