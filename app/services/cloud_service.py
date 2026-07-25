import os
from app.services.azure_service import AzureManager

azure = AzureManager()


def get_subscription():

    return azure.get_subscription_id()


def get_resource_groups():

    return azure.get_resource_groups()


def get_virtual_machines():

    return azure.get_virtual_machines()


def get_public_ips():

    return azure.get_public_ips()

RESOURCE_GROUP = os.getenv("AZURE_RESOURCE_GROUP")
VM_NAME = os.getenv("AZURE_VM_NAME")

def get_vm_status():

    return azure.get_vm_status(

        os.getenv("AZURE_RESOURCE_GROUP"),

        os.getenv("AZURE_VM_NAME")

    )


def start_vm():

    azure.start_vm(
        RESOURCE_GROUP,
        VM_NAME
    )


def stop_vm():

    azure.stop_vm(
        RESOURCE_GROUP,
        VM_NAME
    )


def restart_vm():

    azure.restart_vm(
        RESOURCE_GROUP,
        VM_NAME
    )

    