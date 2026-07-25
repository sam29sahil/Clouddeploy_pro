from app.services.docker_service import get_all_containers

containers = get_all_containers()

print("✅ Docker Connected Successfully!")

if not containers:
    print("No Docker containers found.")
else:
    for container in containers:
        print(f"{container.name} | {container.status}")
        