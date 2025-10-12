from django.db import migrations
from datetime import datetime


def add_test_users(apps, schema_editor):
    User = apps.get_model('main', 'User')

    users_data = [
        {
            "id": 1,
            "password": "pbkdf2_sha256$1000000$fyoH0OBiYfXL07ap9aPj4K$d3Jj5iPdJ25kSdkP+H8xHhu28PegUTxa6OlNC8yv1TM=",
            "username": "testuser",
            "first_name": "",
            "last_name": "",
            "email": "test@example.com",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-07T13:10:28.300912+00:00"),
        },
        {
            "id": 2,
            "password": "pbkdf2_sha256$1000000$abAvE2GkKUN7FfmDc5RYrQ$PF96x6uXmTCXYeNVO8EhRYeYCy8ZIO969PqZ0uBsd5A=",
            "username": "123456",
            "first_name": "Test",
            "last_name": "Tset",
            "email": "Test123@gmail.com",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-07T14:23:14.056522+00:00"),
        },
        {
            "id": 3,
            "password": "pbkdf2_sha256$1000000$lYAz2OUY7Ev3ofechozNUo$T1ICe7hMhqnAbIUl1C5O7uD6BPqhwvcLnpmkz7NPyBg=",
            "username": "123",
            "first_name": "cyd",
            "last_name": "lui",
            "email": "cydlui123@gmail.com",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-07T14:41:50.811899+00:00"),
        },
        {
            "id": 4,
            "password": "pbkdf2_sha256$1000000$fOGoNNbW5at89BCsxVDU9i$PgZaqtq7KO4n2Q+BrNqawohV3Ir1T0mN73H1q9wafus=",
            "username": "6543221",
            "first_name": "imdc",
            "last_name": "imdc",
            "email": "imdc654@gmail.com",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-07T14:47:05.715701+00:00"),
        },
        {
            "id": 5,
            "password": "pbkdf2_sha256$1000000$vi86VulUPySkQ6pYH5iORm$fpXBIufbXpiwNu2NO+IUX3e1eyNXr1C2UoBJIaITw4Q=",
            "username": "123456789",
            "first_name": "New",
            "last_name": "Account",
            "email": "random123@gmail.com",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-09T09:34:56.726256+00:00"),
        },
        {
            "id": 6,
            "password": "pbkdf2_sha256$1000000$tk6AfomwjRIhmFcHBWyGGP$CL+xKu+rbbSlT5yTSJ4Ridhg3aiVulCp5n3GSurZQgs=",
            "username": "webtest",
            "first_name": "",
            "last_name": "",
            "email": "",
            "is_staff": False,
            "is_active": True,
            "is_superuser": False,
            "date_joined": datetime.fromisoformat("2025-10-09T11:22:14.445076+00:00"),
        },
    ]

    for data in users_data:
        User.objects.update_or_create(id=data["id"], defaults=data)


def remove_test_users(apps, schema_editor):
    User = apps.get_model('main', 'User')
    User.objects.filter(id__in=[1, 2, 3, 4, 5, 6]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0001_create_auth_user'),
    ]

    operations = [
        migrations.RunPython(add_test_users, remove_test_users),
    ]
