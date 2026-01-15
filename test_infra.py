import docker

try:
    # Connect to the Docker Daemon running on your Mac
    client = docker.from_env()
    
    # Check if we can talk to it
    info = client.info()
    
    print("✅ SUCCESS: Connected to Docker Engine!")
    print(f"   - Engine Version: {info['ServerVersion']}")
    print(f"   - Running Containers: {info['ContainersRunning']}")
    
except docker.errors.DockerException:
    print("❌ ERROR: Could not connect to Docker.")
    print("   - Is Docker Desktop running?")
    print("   - Do you see the whale icon in your menu bar?")