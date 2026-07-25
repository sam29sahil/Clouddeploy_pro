from app.services.cloud_service import get_resource_groups

groups = get_resource_groups()

for group in groups:

    print(group.name)