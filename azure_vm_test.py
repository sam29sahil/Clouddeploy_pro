from app.services.cloud_service import get_virtual_machines

vms = get_virtual_machines()

print("\n===== AZURE VIRTUAL MACHINES =====\n")

for vm in vms:
    print(vm.name)

print("\n===============================\n")