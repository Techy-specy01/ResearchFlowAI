import subprocess
import sys
import os
import time
import signal

BASE = os.path.dirname(os.path.abspath(__file__))


def main():
    # Start FastAPI
    api = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"], cwd=BASE)
    # Start Streamlit
    ui = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app/frontend/dashboard.py"], cwd=BASE)

    def shutdown(signum, frame):
        api.terminate()
        ui.terminate()
        sys.exit(0)

    signal.signal(signal.SIGINT, shutdown)
    signal.signal(signal.SIGTERM, shutdown)

    api.wait()
    ui.wait()


if __name__ == "__main__":
    main()
