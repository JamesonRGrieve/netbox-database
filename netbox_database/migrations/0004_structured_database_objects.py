# SPDX-License-Identifier: AGPL-3.0-or-later
# Hand-authored additive migration (NetBox disables makemigrations in production). Verify with:
#   python manage.py makemigrations netbox_database --check --dry-run
from __future__ import annotations

from typing import TYPE_CHECKING

import django.contrib.postgres.fields
import django.db.models.deletion
import taggit.managers
import utilities.json
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation

_BASE = [
    ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False)),
    ("created", models.DateTimeField(auto_now_add=True, blank=True, null=True)),
    ("last_updated", models.DateTimeField(auto_now=True, blank=True, null=True)),
    (
        "custom_field_data",
        models.JSONField(blank=True, default=dict, encoder=utilities.json.CustomFieldJSONEncoder),
    ),
]
_TAGS = ("tags", taggit.managers.TaggableManager(through="extras.TaggedItem", to="extras.Tag"))


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [("extras", "__first__"), ("netbox_database", "0003_mariadb_replication")]

    operations: list[Operation] = [
        migrations.CreateModel(
            name="PostgresPublication",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100)),
                ("all_tables", models.BooleanField(default=False)),
                (
                    "tables",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.CharField(max_length=255),
                        blank=True,
                        default=list,
                        size=None,
                    ),
                ),
                ("publish_insert", models.BooleanField(default=True)),
                ("publish_update", models.BooleanField(default=True)),
                ("publish_delete", models.BooleanField(default=True)),
                ("publish_truncate", models.BooleanField(default=True)),
                (
                    "database",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="publications",
                        to="netbox_database.database",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Postgres Publication",
                "ordering": ["database", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("database", "name"),
                        name="netbox_database_pgpublication_unique_database_name",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="PostgresSubscription",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100)),
                (
                    "connection_ref",
                    models.CharField(
                        help_text="OpenBao path for the publisher conninfo.", max_length=255
                    ),
                ),
                (
                    "publications",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.CharField(max_length=100),
                        blank=True,
                        default=list,
                        size=None,
                    ),
                ),
                ("slot_name", models.CharField(blank=True, max_length=100)),
                ("enabled", models.BooleanField(default=True)),
                ("create_slot", models.BooleanField(default=True)),
                (
                    "database",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="subscriptions",
                        to="netbox_database.database",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Postgres Subscription",
                "ordering": ["database", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("database", "name"),
                        name="netbox_database_pgsubscription_unique_database_name",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="PostgresTablespace",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100)),
                ("location", models.CharField(max_length=255)),
                ("owner", models.CharField(blank=True, max_length=100)),
                (
                    "server",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="tablespaces",
                        to="netbox_database.databaseserver",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Postgres Tablespace",
                "ordering": ["server", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("server", "name"),
                        name="netbox_database_pgtablespace_unique_server_name",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="PostgresExtension",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100)),
                ("schema", models.CharField(blank=True, max_length=100)),
                ("version", models.CharField(blank=True, max_length=64)),
                (
                    "database",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="postgres_extensions",
                        to="netbox_database.database",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Postgres Extension",
                "ordering": ["database", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("database", "name"),
                        name="netbox_database_pgextension_unique_database_name",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="PostgresReplicationSlot",
            fields=[
                *_BASE,
                ("name", models.CharField(max_length=100)),
                ("slot_type", models.CharField(max_length=16)),
                (
                    "plugin",
                    models.CharField(
                        blank=True,
                        help_text="Logical decoding plugin; blank for physical slots.",
                        max_length=100,
                    ),
                ),
                ("temporary", models.BooleanField(default=False)),
                (
                    "server",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="replication_slots",
                        to="netbox_database.databaseserver",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Postgres Replication Slot",
                "ordering": ["server", "name"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("server", "name"), name="netbox_database_pgslot_unique_server_name"
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="RedisAclUser",
            fields=[
                *_BASE,
                ("username", models.CharField(max_length=100)),
                ("enabled", models.BooleanField(default=True)),
                (
                    "credential_ref",
                    models.CharField(
                        blank=True, help_text="OpenBao path for the ACL password.", max_length=255
                    ),
                ),
                (
                    "key_patterns",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.CharField(max_length=255),
                        blank=True,
                        default=list,
                        size=None,
                    ),
                ),
                (
                    "channel_patterns",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.CharField(max_length=255),
                        blank=True,
                        default=list,
                        size=None,
                    ),
                ),
                (
                    "commands",
                    django.contrib.postgres.fields.ArrayField(
                        base_field=models.CharField(max_length=100),
                        blank=True,
                        default=list,
                        size=None,
                    ),
                ),
                (
                    "server",
                    models.ForeignKey(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="redis_acl_users",
                        to="netbox_database.databaseserver",
                    ),
                ),
                _TAGS,
            ],
            options={
                "verbose_name": "Redis ACL User",
                "ordering": ["server", "username"],
                "constraints": [
                    models.UniqueConstraint(
                        fields=("server", "username"),
                        name="netbox_database_redisacluser_unique_server_username",
                    )
                ],
            },
        ),
        migrations.CreateModel(
            name="WsrepTuning",
            fields=[
                *_BASE,
                (
                    "slave_threads",
                    models.PositiveIntegerField(
                        blank=True, help_text="wsrep_slave_threads", null=True
                    ),
                ),
                (
                    "fc_limit",
                    models.PositiveIntegerField(blank=True, help_text="gcs.fc_limit", null=True),
                ),
                (
                    "fc_factor",
                    models.DecimalField(
                        blank=True,
                        decimal_places=4,
                        help_text="gcs.fc_factor",
                        max_digits=5,
                        null=True,
                    ),
                ),
                (
                    "gcache_size",
                    models.CharField(blank=True, help_text="gcache.size", max_length=32, null=True),
                ),
                (
                    "gcache_page_size",
                    models.CharField(
                        blank=True, help_text="gcache.page_size", max_length=32, null=True
                    ),
                ),
                (
                    "gcache_recover",
                    models.BooleanField(blank=True, help_text="gcache.recover", null=True),
                ),
                (
                    "evs_keepalive_period",
                    models.CharField(
                        blank=True, help_text="evs.keepalive_period", max_length=32, null=True
                    ),
                ),
                (
                    "evs_suspect_timeout",
                    models.CharField(
                        blank=True, help_text="evs.suspect_timeout", max_length=32, null=True
                    ),
                ),
                (
                    "evs_inactive_timeout",
                    models.CharField(
                        blank=True, help_text="evs.inactive_timeout", max_length=32, null=True
                    ),
                ),
                (
                    "node",
                    models.OneToOneField(
                        on_delete=django.db.models.deletion.CASCADE,
                        related_name="wsrep_tuning",
                        to="netbox_database.galeranode",
                    ),
                ),
                _TAGS,
            ],
            options={"verbose_name": "wsrep Tuning", "ordering": ["node"]},
        ),
    ]
