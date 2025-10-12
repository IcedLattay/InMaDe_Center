from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0002_insert_auth_user_data'),
    ]

    operations = [
        migrations.CreateModel(
            name='Permission',
            fields=[
                ('id', models.AutoField(primary_key=True, serialize=False)),
                ('name', models.CharField(max_length=255)),
                ('content_type_id', models.IntegerField()),
                ('codename', models.CharField(max_length=100, unique=True)),
            ],
            options={
                'db_table': 'auth_permission',
            },
        ),
    ]
