import docker
import os
import shutil
import tempfile
import uuid

# --- CONFIGURATION MAP ---
# This dictionary defines the rules for every language we support.
LANGUAGE_PROFILES = {
    "cpp": {
        "source_file": "solution.cpp",    # What we name the user's code
        "driver_file": "main.cpp",        # What we name the hidden test code
        # Command: Compile main.cpp (which includes solution) and run it
        "run_cmd": "g++ main.cpp -o app && timeout 2s ./app"
    },
    "python": {
        "source_file": "solution.py",
        "driver_file": "tests.py",
        # Command: Run the test runner directly
        "run_cmd": "timeout 2s python3 tests.py"
    },
    "java": {
        "source_file": "Solution.java",   # Java forces class-name matching
        "driver_file": "Main.java",       # The test runner class
        # Command: Compile BOTH files, then run Main
        "run_cmd": "javac Solution.java Main.java && timeout 2s java Main"
    }
}

class DockerService:
    def __init__(self):
        self.client = docker.from_env()
        # Note: We are now using 'v2' which supports Java
        self.image_name = "ai-sandbox:v2" 

    def run_code(self, user_code: str, language: str, driver_code: str):
        """
        Generic execution engine for ANY language defined in profiles.
        """
        # 1. Validation: Do we support this language?
        profile = LANGUAGE_PROFILES.get(language.lower())
        if not profile:
            return {"status": "error", "output": f"Language '{language}' not supported."}

        # 2. Setup: Create a secure temporary directory
        run_id = str(uuid.uuid4())
        temp_dir = tempfile.mkdtemp(prefix=f"run_{run_id}_")

        try:
            # 3. File Creation: Use the names from the profile
            # Write User Code
            with open(os.path.join(temp_dir, profile["source_file"]), "w") as f:
                f.write(user_code)
            
            # Write Driver/Test Code
            with open(os.path.join(temp_dir, profile["driver_file"]), "w") as f:
                f.write(driver_code)

            # 4. Execution: Spin up the container
            container = self.client.containers.run(
                image=self.image_name,
                # command: "/bin/sh -c 'g++ ...'"
                command=f'/bin/sh -c "{profile["run_cmd"]}"',
                volumes={temp_dir: {'bind': '/app', 'mode': 'rw'}},
                working_dir="/app",
                mem_limit="128m",       # Security Limit
                network_disabled=True,  # Security Limit
                detach=True
            )

            # 5. Wait & Harvest
            try:
                exit_data = container.wait(timeout=3) # 3s Hard limit
                exit_code = exit_data['StatusCode']
                logs = container.logs().decode("utf-8")
            except Exception:
                # If container.wait() times out, the container is stuck
                container.kill()
                exit_code = 124 # Standard timeout code
                logs = "[System]: Execution Timed Out (Possible infinite loop)"

            # 6. Cleanup Container
            container.remove()

            # 7. Final Verdict
            status = "success" if exit_code == 0 else "error"
            if exit_code == 124: status = "timeout"

            return {
                "status": status,
                "output": logs.strip(),
                "exit_code": exit_code
            }

        except Exception as e:
            return {"status": "system_error", "output": str(e)}
        
        finally:
            # 8. Cleanup Host Files
            if os.path.exists(temp_dir):
                shutil.rmtree(temp_dir)