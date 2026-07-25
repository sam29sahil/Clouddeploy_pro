import docker
from docker.errors import DockerException
from datetime import datetime

try:
    client = docker.from_env()
    client.ping()   # Verify Docker is reachable
except DockerException:
    client = None


def get_all_containers():

    if client is None:
        return []

    return client.containers.list(all=True)


def get_running_containers():
    return client.containers.list()


def get_container_count():
    return len(client.containers.list(all=True))


def get_running_container_count():
    return len(client.containers.list())


def get_container(container_id):
    return client.containers.get(container_id)


def stop_container(container_id):
    get_container(container_id).stop()


def start_container(container_id):
    get_container(container_id).start()


def restart_container(container_id):
    get_container(container_id).restart()


def get_container_logs(container_id):
    return get_container(container_id).logs(
        tail=100
    ).decode("utf-8")

def get_container_info(container):

    container.reload()

    return {

        "id": container.id,

        "name": container.name,

        "image": (
            container.image.tags[0]
            if container.image.tags
            else "Unknown"
        ),

        "status": container.status,

        "created": container.attrs["Created"][:19].replace("T", " "),

        "ports": container.attrs["NetworkSettings"]["Ports"],

    }
def inspect_container(container_id):

    container = get_container(container_id)

    container.reload()

    return {

        "id": container.id,

        "short_id": container.short_id,

        "name": container.name,

        "image": (
            container.image.tags[0]
            if container.image.tags
            else "Unknown"
        ),

        "status": container.status,

        "created": container.attrs["Created"],

        "command": container.attrs["Config"]["Cmd"],

        "environment": container.attrs["Config"]["Env"],

        "ports": container.attrs["NetworkSettings"]["Ports"],

        "mounts": container.attrs["Mounts"],

        "restart_policy": (
            container.attrs["HostConfig"]["RestartPolicy"]["Name"]
        ),

    }