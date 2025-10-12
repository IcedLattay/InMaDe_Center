from django.db import migrations

def insert_auth_permissions(apps, schema_editor):
    Permission = apps.get_model('main', 'Permission')

    data = [
        (1, 'Can add log entry', 1, 'add_logentry'),
        (2, 'Can change log entry', 1, 'change_logentry'),
        (3, 'Can delete log entry', 1, 'delete_logentry'),
        (4, 'Can view log entry', 1, 'view_logentry'),
        (5, 'Can add permission', 2, 'add_permission'),
        (6, 'Can change permission', 2, 'change_permission'),
        (7, 'Can delete permission', 2, 'delete_permission'),
        (8, 'Can view permission', 2, 'view_permission'),
        (9, 'Can add group', 3, 'add_group'),
        (10, 'Can change group', 3, 'change_group'),
        (11, 'Can delete group', 3, 'delete_group'),
        (12, 'Can view group', 3, 'view_group'),
        (13, 'Can add user', 4, 'add_user'),
        (14, 'Can change user', 4, 'change_user'),
        (15, 'Can delete user', 4, 'delete_user'),
        (16, 'Can view user', 4, 'view_user'),
        (17, 'Can add content type', 5, 'add_contenttype'),
        (18, 'Can change content type', 5, 'change_contenttype'),
        (19, 'Can delete content type', 5, 'delete_contenttype'),
        (20, 'Can view content type', 5, 'view_contenttype'),
        (21, 'Can add session', 6, 'add_session'),
        (22, 'Can change session', 6, 'change_session'),
        (23, 'Can delete session', 6, 'delete_session'),
        (24, 'Can view session', 6, 'view_session'),
    ]

    for id, name, content_type_id, codename in data:
        Permission.objects.update_or_create(
            id=id,
            defaults={
                'name': name,
                'content_type_id': content_type_id,
                'codename': codename
            }
        )


def delete_auth_permissions(apps, schema_editor):
    Permission = apps.get_model('main', 'Permission')
    Permission.objects.filter(id__in=range(1, 25)).delete()


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0003_create_auth_permission'),
    ]

    operations = [
        migrations.RunPython(insert_auth_permissions, delete_auth_permissions),
    ]
