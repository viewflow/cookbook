from django.contrib.auth.models import Group, Permission, User

from claims.models import Claim

employee = User.objects.create_user("sam")
for name, role in [("mia", "Managers"), ("fin", "Finance")]:
    group = Group.objects.create(name=role)
    group.permissions.set(
        Permission.objects.filter(
            content_type__app_label="claims",
            codename__in=["view_claim", "view_decision"],
        )
    )
    user = User.objects.create_user(name, password="demo", is_staff=True)
    user.groups.add(group)

Claim.objects.create(employee=employee, amount=48, receipt="Airport taxi USD 48.00")
Claim.objects.create(employee=employee, amount=180, receipt="Hotel total USD 108.00")
