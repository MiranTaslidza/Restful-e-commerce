from django.db import migrations


def create_user_groups(apps, schema_editor):
    Group = apps.get_model('auth', 'Group')
    db_alias = schema_editor.connection.alias

    groups = [
        'Customer', # 'Kupac'
        'Seller', # 'Prodavac'
        'Warehouse Manager', # 'Voditelj skladišta'
        'Accountant', # 'Računovođa'
        'Support', # 'Podrška'
        'Director', # 'Direktor'
        'Administrator', # 'Administrator'
    ]

    for group_name in groups:
        Group.objects.using(db_alias).get_or_create(
            name=group_name
        )


class Migration(migrations.Migration):

    dependencies = [
        ('auth', '0012_alter_user_first_name_max_length'),
        ('users', '0008_address'),
    ]

    operations = [
        migrations.RunPython(
            create_user_groups,
            migrations.RunPython.noop
        ),
    ]