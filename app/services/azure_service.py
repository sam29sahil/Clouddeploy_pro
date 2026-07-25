import os

from dotenv import load_dotenv

from azure.identity import AzureCliCredential
from azure.mgmt.compute.models import InstanceViewTypes
from azure.mgmt.resource.resources import ResourceManagementClient
from azure.mgmt.compute import ComputeManagementClient
from azure.mgmt.network import NetworkManagementClient

load_dotenv()


class AzureManager:    

    def __init__(self):

        self.subscription_id = os.getenv("AZURE_SUBSCRIPTION_ID")

        self.credential = AzureCliCredential()

        self.resource_client = ResourceManagementClient(
            self.credential,
            self.subscription_id
        )

        self.compute_client = ComputeManagementClient(
            self.credential,
            self.subscription_id
        )

        self.network_client = NetworkManagementClient(
            self.credential,
            self.subscription_id
        )

    def get_vm_status(self, resource_group, vm_name):

        instance = self.compute_client.virtual_machines.instance_view(
            resource_group,
            vm_name
        )

        for status in instance.statuses:

            if status.code.startswith("PowerState/"):

                return status.display_status

        return "Unknown"   
    
    def start_vm(self, resource_group, vm_name):

        poller = self.compute_client.virtual_machines.begin_start(
            resource_group,
            vm_name
        )

        poller.result()

    def stop_vm(self, resource_group, vm_name):

        poller = self.compute_client.virtual_machines.begin_deallocate(
            resource_group,
            vm_name
        )

        poller.result()    

    def restart_vm(self, resource_group, vm_name):

        poller = self.compute_client.virtual_machines.begin_restart(
            resource_group,
            vm_name
        )

        poller.result()

    def get_subscription_id(self):
        return self.subscription_id


    def get_resource_groups(self):
        return list(
            self.resource_client.resource_groups.list()
    )


    def get_virtual_machines(self):
        return list(
            self.compute_client.virtual_machines.list_all()
        )


    def get_public_ips(self):
        return list(
            self.network_client.public_ip_addresses.list_all()
        )