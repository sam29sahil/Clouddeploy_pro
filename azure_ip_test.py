from app.services.cloud_service import get_public_ips

ips = get_public_ips()

print("\n===== PUBLIC IPS =====\n")

for ip in ips:
    print(ip.name)
    print(ip.ip_address)
    print("-------------------")

print("\n======================\n")