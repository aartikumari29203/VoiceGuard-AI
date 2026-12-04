

import subprocess
import sys
import time

processes = []

try:
    # Step 1: Run sample evaluation
    print("\n========== SAMPLE EVALUATION ==========\n")

    subprocess.run(
        [sys.executable, "check_engine.py"],
        check=True
    )

    print("\nSample evaluation completed successfully.\n")

    # Step 2: Start FastAPI
    api = subprocess.Popen([
        sys.executable, "-m", "uvicorn",
        "src.api:app",
        "--host", "0.0.0.0",
        "--port", "8000"
    ])
    processes.append(api)

    time.sleep(2)

    if api.poll() is not None:
        raise RuntimeError("FastAPI failed to start.")

    # Step 3: Start Streamlit
    dashboard = subprocess.Popen([
        sys.executable, "-m", "streamlit",
        "run", "dashboard/app.py",
        "--server.address", "0.0.0.0",
        "--server.port", "8501",
        "--server.headless", "true"
    ])
    processes.append(dashboard)

    print("VoiceGuard API: http://localhost:8000/docs")
    print("VoiceGuard Dashboard: http://localhost:8501")
    print("Press Ctrl+C to stop both services.")

    while True:
        if any(p.poll() is not None for p in processes):
            raise RuntimeError("A VoiceGuard service stopped unexpectedly.")
        time.sleep(1)

except KeyboardInterrupt:
    print("\nStopping VoiceGuard AI...")

finally:
    for process in processes:
        if process.poll() is None:
            process.terminate()

    for process in processes:
        try:
            process.wait(timeout=5)
        except subprocess.TimeoutExpired:
            process.kill()

