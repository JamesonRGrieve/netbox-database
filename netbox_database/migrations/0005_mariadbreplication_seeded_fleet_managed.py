# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

import django.core.validators
from django.db import migrations, models

if TYPE_CHECKING:
    from django.db.migrations.operations.base import Operation


class Migration(migrations.Migration):
    dependencies: list[tuple[str, str]] = [("netbox_database", "0004_structured_database_objects")]

    operations: list[Operation] = [
        migrations.AddField(
            model_name="mariadbreplication",
            name="seeded",
            field=models.BooleanField(
                default=False,
                help_text="Every node holds the primary's data (seed restore done), so replication may be started.",
            ),
        ),
        migrations.AddField(
            model_name="mariadbreplication",
            name="fleet_managed",
            field=models.BooleanField(
                default=True,
                help_text="Realized by the shared WordPress replication fleet; false for a group with its own dedicated config.",
            ),
        ),
        migrations.AddField(
            model_name="mariadbreplication",
            name="pair_label",
            field=models.CharField(
                blank=True,
                default="",
                max_length=64,
                help_text="Label the realizer gives the group; it names the replication account (repl_<label>). Empty: derived from the name.",
            ),
        ),
        migrations.AddField(
            model_name="mariadbreplication",
            name="bind_address",
            field=models.GenericIPAddressField(
                blank=True,
                null=True,
                help_text="Listen address written into each node's replication config. NULL: the line is omitted (bind managed elsewhere).",
            ),
        ),
        migrations.AddField(
            model_name="mariadbreplication",
            name="binlog_expire_days",
            field=models.PositiveSmallIntegerField(
                blank=True,
                null=True,
                validators=[django.core.validators.MinValueValidator(1)],
                help_text="Days of binary logs each node keeps. NULL: the engine realizer's default.",
            ),
        ),
    ]
