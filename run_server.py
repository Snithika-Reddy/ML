import sys
import subprocess
import time

def main():
    cmd = [
        sys.executable,
        "-m",
        "uvicorn",
        "backend.app.main:app",
        "--host",
        "127.0.0.1",
        "--port",
        "8000",
        "--reload"
    ]
    while True:
        try:
            proc = subprocess.Popen(cmd)
            proc.wait()
        except KeyboardInterrupt:
            break
        except Exception as err:
            time.sleep(1)
        time.sleep(1)

if __name__ == "__main__":
    main()
