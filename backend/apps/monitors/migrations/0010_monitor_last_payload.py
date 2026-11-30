from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("monitors", "0009_http_auth_link_ok"),
    ]

    operations = [
        migrations.AddField(
            model_name="monitor",
            name="last_payload",
            field=models.JSONField(blank=True, default=None, null=True),
        ),
    ]
