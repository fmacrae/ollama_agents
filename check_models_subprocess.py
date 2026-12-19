import subprocess

try:
    result = subprocess.run(['ollama', 'list'], capture_output=True, text=True)
    lines = result.stdout.strip().split('\n')
    models = []
    # Skip header
    for line in lines[1:]:
        if line.strip():
            parts = line.split()
            if parts:
                models.append(parts[0])
    print(models)
except Exception as e:
    print(f"Error: {e}")
