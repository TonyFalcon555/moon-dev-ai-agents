import subprocess
import time
import sys

def wait_for_docker():
    print("Waiting for Docker to start...")
    for i in range(60):
        try:
            result = subprocess.run(['docker', 'info'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            if result.returncode == 0:
                print("Docker is running!")
                return
        except Exception:
            pass
        time.sleep(2)
        print(".", end="", flush=True)
    
    print("\nTimed out waiting for Docker.")
    sys.exit(1)

if __name__ == "__main__":
    wait_for_docker()
