import subprocess
import sys
import time
import os

os.chdir('C:/saiai-backend')
print("Starting saiAI backend server...")

proc = subprocess.Popen(
    [sys.executable, '-m', 'uvicorn', 'app.main:app', '--host', '0.0.0.0', '--port', '8000'],
    stdout=subprocess.PIPE,
    stderr=subprocess.PIPE
)

# Wait for server to be ready
max_attempts = 30
for i in range(max_attempts):
    try:
        import urllib.request
        response = urllib.request.urlopen('http://localhost:8000/', timeout=1)
        if response.status == 200:
            print("Server is ready!")
            print(response.read().decode())
            break
    except:
        time.sleep(1)
        print(f"Waiting for server... ({i+1}/{max_attempts})")
else:
    print("Server may not have started properly")
    stdout, stderr = proc.communicate(timeout=5)
    print("STDOUT:", stdout.decode() if stdout else "None")
    print("STDERR:", stderr.decode() if stderr else "None")
