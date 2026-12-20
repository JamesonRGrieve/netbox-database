# SPDX-License-Identifier: AGPL-3.0-or-later
"""Native database-server source-of-truth models. ``DatabaseServer`` is the anchor: an engine
instance on a ``dcim.Device`` **or** a ``virtualization.VirtualMachine`` (exactly one), optionally
linked to the ``netbox_services.ServiceInstance`` that deployed it. Its tuned config surface is a
per-server 1:1 (``MariaDBConfig`` / ``PostgresConfig``), and the logical objects on it
(``Database`` / ``DatabaseUser`` / ``DatabaseGrant``) plus the engine-native HA clusters
(``GaleraCluster`` / ``PostgresCluster`` and their nodes) hang off it.

FKs to core/sibling models use STRING labels ("dcim.Device", "virtualization.VirtualMachine",
"netbox_services.ServiceInstance") — never import those into this module.

SECRET POLICY: a database password is NEVER a field here. ``DatabaseUser.credential_ref`` is an
OpenBao path reference (the netbox-services convention); the secret value stays in OpenBao.

CONFIG SEMANTICS: the nullable typed fields on ``MariaDBConfig`` / ``PostgresConfig`` mean "let the
engine default apply" when NULL — a set value overrides. This mirrors the netbox-zfs settable-field
precedent (NULL = inherited/default, a real value = explicit).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, ClassVar

from dcim.models import Device
from django.contrib.postgres.fields import ArrayField
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.urls import reverse
from netbox.models import NetBoxModel
from netbox_services.hostscope import check_service_host
from netbox_services.validators import validate_openbao_ref
from virtualization.models import VirtualMachine

from .choices import (
    DatabaseEngineChoices,
    GaleraSSTMethodChoices,
    MariaDBReplicationRoleChoices,
    MariaDBReplicationSyncChoices,
    MariaDBReplicationTopologyChoices,
    MongoStorageEngineChoices,
    MosquittoPersistenceChoices,
    PostgresHAModeChoices,
    PostgresRoleChoices,
    PostgresSlotTypeChoices,
    RedisMaxmemoryPolicyChoices,
)

# Engines that share the MySQL wire protocol + my.cnf surface (MariaDBConfig, Galera).
MYSQL_FAMILY_ENGINES = (DatabaseEngineChoices.MARIADB, DatabaseEngineChoices.MYSQL)
# Engines that share the Redis wire protocol + redis.conf surface (RedisConfig).
REDIS_FAMILY_ENGINES = (DatabaseEngineChoices.REDIS, DatabaseEngineChoices.VALKEY)


class DatabaseServer(NetBoxModel):
    """A single relational database engine instance. Installed onto exactly one of a raw-OS
    ``dcim.Device`` or a ``virtualization.VirtualMachine`` (enforced by :meth:`clean`), optionally
    the ``netbox_services.ServiceInstance`` it was deployed as. ``version`` is the apt/pkg target
    (e.g. ``10.11`` for MariaDB, ``16`` for PostgreSQL)."""

    name: models.CharField[str] = models.CharField(max_length=100, unique=True)
    engine: models.CharField[str] = models.CharField(max_length=16, choices=DatabaseEngineChoices)
    version: models.CharField[str] = models.CharField(
        max_length=32, help_text="Engine version target (e.g. 10.11, 16)."
    )
    port: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        help_text="TCP listen port (3306 MySQL family, 5432 Postgres)."
    )
    listen_address: models.CharField[str] = models.CharField(
        max_length=255, default="0.0.0.0", help_text="Bind address / listen_addresses."
    )
    data_dir: models.CharField[str] = models.CharField(max_length=255, blank=True, help_text="On-disk data directory.")
    on_zfs: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Data dir is ZFS-backed (drives the COW-aware config knobs)."
    )
    device_id: int | None
    device: models.ForeignKey[Any | None] = models.ForeignKey(
        "dcim.Device",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="database_servers",
    )
    virtual_machine_id: int | None
    virtual_machine: models.ForeignKey[Any | None] = models.ForeignKey(
        "virtualization.VirtualMachine",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="database_servers",
    )
    service_instance_id: int | None
    service_instance: models.ForeignKey[Any | None] = models.ForeignKey(
        "netbox_services.ServiceInstance",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="database_servers",
        help_text="The netbox-services instance this server was deployed as (composition link).",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "Database Server"

    def __str__(self) -> str:
        return f"{self.name} ({self.engine} {self.version})"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:databaseserver", args=[self.pk])

    def get_engine_color(self) -> str | None:
        return DatabaseEngineChoices.colors.get(self.engine)

    @property
    def host(self) -> Device | VirtualMachine | None:
        """The install target — the device or the VM, whichever is set."""
        return self.device or self.virtual_machine

    def clean(self) -> None:
        super().clean()
        if bool(self.device_id) == bool(self.virtual_machine_id):
            raise ValidationError("Set exactly one of device or virtual_machine as the host.")
        check_service_host(self)


class MariaDBConfig(NetBoxModel):
    """Per-server MariaDB/MySQL tuning (the managed ``99-ansible.cnf`` surface). Every field is
    nullable: NULL = let the engine default apply, a value = explicit override. The ZFS-only knobs
    (``innodb_doublewrite``, ``innodb_flush_method``) are emitted only when the server is on ZFS."""

    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="mariadb_config"
    )
    innodb_buffer_pool_size: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="e.g. 128M, 4G (NULL = engine default)."
    )
    max_connections: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    character_set_server: models.CharField[str] = models.CharField(max_length=64, default="utf8mb4")
    collation_server: models.CharField[str] = models.CharField(max_length=64, default="utf8mb4_unicode_ci")
    innodb_doublewrite: models.BooleanField[bool | None] = models.BooleanField(
        null=True, blank=True, help_text="ZFS COW: set 0 to skip the redundant doublewrite buffer."
    )
    innodb_flush_method: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="ZFS COW: fsync (avoid O_DIRECT vs ARC)."
    )
    bind_address: models.CharField[str | None] = models.CharField(
        max_length=255,
        null=True,
        blank=True,
        help_text="my.cnf bind-address override (NULL = use the server's listen_address).",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["server"]
        verbose_name = "MariaDB Config"

    def __str__(self) -> str:
        return f"MariaDB config: {self.server}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:mariadbconfig", args=[self.pk])


class PostgresConfig(NetBoxModel):
    """Per-server PostgreSQL tuning (the managed ``postgresql.conf`` surface). Sizing fields are
    nullable (NULL = engine default). The ZFS-only WAL knobs (``wal_init_zero``, ``wal_recycle``
    off) are emitted only when the server is on ZFS; ``password_encryption`` defaults to
    ``scram-sha-256`` to match the pg_hba policy."""

    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="postgres_config"
    )
    shared_buffers: models.CharField[str | None] = models.CharField(max_length=32, null=True, blank=True)
    effective_cache_size: models.CharField[str | None] = models.CharField(max_length=32, null=True, blank=True)
    work_mem: models.CharField[str | None] = models.CharField(max_length=32, null=True, blank=True)
    maintenance_work_mem: models.CharField[str | None] = models.CharField(max_length=32, null=True, blank=True)
    max_connections: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(null=True, blank=True)
    wal_init_zero: models.BooleanField[bool | None] = models.BooleanField(
        null=True, blank=True, help_text="ZFS COW: set off to skip WAL pre-allocation zeroing."
    )
    wal_recycle: models.BooleanField[bool | None] = models.BooleanField(
        null=True, blank=True, help_text="ZFS COW: set off to skip WAL segment recycling."
    )
    password_encryption: models.CharField[str] = models.CharField(max_length=32, default="scram-sha-256")
    listen_addresses: models.CharField[str] = models.CharField(max_length=255, default="*")

    class Meta:
        ordering: ClassVar[list[str]] = ["server"]
        verbose_name = "Postgres Config"

    def __str__(self) -> str:
        return f"Postgres config: {self.server}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgresconfig", args=[self.pk])


class MongoDBConfig(NetBoxModel):
    """Per-server MongoDB tuning (the managed ``mongod.conf`` surface). Nullable sizing fields mean
    "let the engine default apply" when NULL. ``clean()`` gates the server to the ``mongodb`` engine.
    ``repl_set_name`` names the replica set (blank = standalone)."""

    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="mongodb_config"
    )
    storage_engine: models.CharField[str] = models.CharField(
        max_length=16,
        choices=MongoStorageEngineChoices,
        default=MongoStorageEngineChoices.WIREDTIGER,
    )
    cache_size_gb: models.DecimalField[Decimal | None] = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        null=True,
        blank=True,
        help_text="WiredTiger cache size in GB (NULL = engine default).",
    )
    repl_set_name: models.CharField[str] = models.CharField(
        max_length=100, blank=True, help_text="Replica set name (blank = standalone)."
    )
    bind_ip: models.CharField[str] = models.CharField(
        max_length=255, default="0.0.0.0", help_text="net.bindIp bind address."
    )
    auth_enabled: models.BooleanField[bool] = models.BooleanField(
        default=True, help_text="security.authorization enabled (SCRAM auth)."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["server"]
        verbose_name = "MongoDB Config"

    def __str__(self) -> str:
        return f"MongoDB config: {self.server}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:mongodbconfig", args=[self.pk])

    def get_storage_engine_color(self) -> str | None:
        return MongoStorageEngineChoices.colors.get(self.storage_engine)

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine != DatabaseEngineChoices.MONGODB:
            raise ValidationError("A MongoDB config requires a MongoDB server engine.")


class RedisConfig(NetBoxModel):
    """Per-server Redis/Valkey tuning (the managed ``redis.conf`` surface). ``clean()`` gates the
    server to the ``redis``/``valkey`` engines. ``requirepass_ref`` is an OpenBao PATH — never the
    password value (the netbox-services secret-ref convention)."""

    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="redis_config"
    )
    maxmemory: models.CharField[str] = models.CharField(
        max_length=32, blank=True, help_text="maxmemory cap (e.g. 512mb); blank = no limit."
    )
    maxmemory_policy: models.CharField[str] = models.CharField(
        max_length=16,
        choices=RedisMaxmemoryPolicyChoices,
        default=RedisMaxmemoryPolicyChoices.NOEVICTION,
    )
    appendonly: models.BooleanField[bool] = models.BooleanField(default=False, help_text="AOF persistence enabled.")
    save_rule: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="RDB save points (e.g. '900 1 300 10')."
    )
    databases: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        default=16, help_text="Number of logical DBs."
    )
    requirepass_ref: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="OpenBao path for requirepass — NEVER the secret."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["server"]
        verbose_name = "Redis Config"

    def __str__(self) -> str:
        return f"Redis config: {self.server}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:redisconfig", args=[self.pk])

    def get_maxmemory_policy_color(self) -> str | None:
        return RedisMaxmemoryPolicyChoices.colors.get(self.maxmemory_policy)

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine not in REDIS_FAMILY_ENGINES:
            raise ValidationError("A Redis config requires a Redis or Valkey server engine.")


class MosquittoConfig(NetBoxModel):
    """Per-server Mosquitto (MQTT broker) tuning (the managed ``mosquitto.conf`` surface).
    ``clean()`` gates the server to the ``mosquitto`` engine. ``password_file_ref`` is an OpenBao
    PATH — never the password-file contents. ``max_connections`` of ``-1`` = unlimited (broker
    default)."""

    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="mosquitto_config"
    )
    persistence: models.CharField[str] = models.CharField(
        max_length=16, choices=MosquittoPersistenceChoices, default=MosquittoPersistenceChoices.FILE
    )
    allow_anonymous: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Accept unauthenticated clients."
    )
    max_connections: models.IntegerField[int] = models.IntegerField(
        default=-1, help_text="Concurrent client cap (-1 = unlimited)."
    )
    password_file_ref: models.CharField[str] = models.CharField(
        max_length=255,
        blank=True,
        help_text="OpenBao path for the password file — NEVER the secret.",
    )
    tls_enabled: models.BooleanField[bool] = models.BooleanField(default=False, help_text="TLS listener enabled.")

    class Meta:
        ordering: ClassVar[list[str]] = ["server"]
        verbose_name = "Mosquitto Config"

    def __str__(self) -> str:
        return f"Mosquitto config: {self.server}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:mosquittoconfig", args=[self.pk])

    def get_persistence_color(self) -> str | None:
        return MosquittoPersistenceChoices.colors.get(self.persistence)

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine != DatabaseEngineChoices.MOSQUITTO:
            raise ValidationError("A Mosquitto config requires a Mosquitto server engine.")


class Database(NetBoxModel):
    """A logical database on a server. The provider CRUDs the database object itself (via the
    composed cyrilgdn/postgresql or petoju/mysql community provider); table schema is NOT modeled
    here — apps own that."""

    server_id: int
    server: models.ForeignKey[DatabaseServer] = models.ForeignKey(
        DatabaseServer, on_delete=models.CASCADE, related_name="databases"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    owner: models.CharField[str] = models.CharField(
        max_length=100, blank=True, help_text="Owning role/user (blank = default)."
    )
    charset: models.CharField[str] = models.CharField(max_length=64, blank=True)
    collation: models.CharField[str] = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["server", "name"]
        verbose_name = "Database"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["server", "name"], name="netbox_database_database_unique_server_name"),
        )

    def __str__(self) -> str:
        return f"{self.server.name}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:database", args=[self.pk])


class DatabaseUser(NetBoxModel):
    """A login role on a server. ``host_scope`` is the MySQL host part (``%`` = any); Postgres
    ignores it. ``credential_ref`` is an OpenBao PATH — never the password value."""

    server_id: int
    server: models.ForeignKey[DatabaseServer] = models.ForeignKey(
        DatabaseServer, on_delete=models.CASCADE, related_name="users"
    )
    username: models.CharField[str] = models.CharField(max_length=100)
    host_scope: models.CharField[str] = models.CharField(
        max_length=255, default="%", help_text="MySQL host part ('%' = any); ignored for Postgres."
    )
    credential_ref: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="OpenBao path for the password — NEVER the secret."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["server", "username", "host_scope"]
        verbose_name = "Database User"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["server", "username", "host_scope"],
                name="netbox_database_databaseuser_unique_server_username_host",
            ),
        )

    def __str__(self) -> str:
        return f"{self.server.name}: {self.username}@{self.host_scope}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:databaseuser", args=[self.pk])


class DatabaseGrant(NetBoxModel):
    """A privilege grant of one user on one database. ``privileges`` is the engine-native grant
    string (e.g. ``ALL``, ``SELECT,INSERT``, ``ALL PRIVILEGES``)."""

    user_id: int
    user: models.ForeignKey[DatabaseUser] = models.ForeignKey(
        DatabaseUser, on_delete=models.CASCADE, related_name="grants"
    )
    database_id: int
    database: models.ForeignKey[Database] = models.ForeignKey(Database, on_delete=models.CASCADE, related_name="grants")
    privileges: models.CharField[str] = models.CharField(
        max_length=255, help_text="Engine-native grant string (e.g. ALL)."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["user", "database"]
        verbose_name = "Database Grant"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["user", "database"],
                name="netbox_database_databasegrant_unique_user_database",
            ),
        )

    def __str__(self) -> str:
        return f"{self.user.username}@{self.database.name}: {self.privileges}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:databasegrant", args=[self.pk])


def _validate_postgres_server(server: DatabaseServer | None) -> None:
    if server and server.engine != DatabaseEngineChoices.POSTGRESQL:
        raise ValidationError("This object requires a PostgreSQL server engine.")


def _validate_openbao_ref(value: str, field_name: str) -> None:
    """netbox-services' one OpenBao-reference rule (N8), reported against ``field_name``."""
    try:
        validate_openbao_ref(value)
    except ValidationError as error:
        raise ValidationError({field_name: error}) from error


class PostgresPublication(NetBoxModel):
    """A logical-replication publication in one PostgreSQL database."""

    database_id: int
    database: models.ForeignKey[Database] = models.ForeignKey(
        Database, on_delete=models.CASCADE, related_name="publications"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    all_tables: models.BooleanField[bool] = models.BooleanField(default=False)
    tables: ArrayField[list[str]] = ArrayField(models.CharField(max_length=255), blank=True, default=list)
    publish_insert: models.BooleanField[bool] = models.BooleanField(default=True)
    publish_update: models.BooleanField[bool] = models.BooleanField(default=True)
    publish_delete: models.BooleanField[bool] = models.BooleanField(default=True)
    publish_truncate: models.BooleanField[bool] = models.BooleanField(default=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["database", "name"]
        verbose_name = "Postgres Publication"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["database", "name"],
                name="netbox_database_pgpublication_unique_database_name",
            ),
        )

    def __str__(self) -> str:
        return f"{self.database}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgrespublication", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        _validate_postgres_server(self.database.server if self.database_id else None)
        if self.all_tables and self.tables:
            raise ValidationError("A publication cannot combine all_tables with an explicit table list.")


class PostgresSubscription(NetBoxModel):
    """A logical-replication subscription. The connection string stays in OpenBao."""

    database_id: int
    database: models.ForeignKey[Database] = models.ForeignKey(
        Database, on_delete=models.CASCADE, related_name="subscriptions"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    connection_ref: models.CharField[str] = models.CharField(
        max_length=255, help_text="OpenBao path for the publisher conninfo."
    )
    publications: ArrayField[list[str]] = ArrayField(models.CharField(max_length=100), blank=True, default=list)
    slot_name: models.CharField[str] = models.CharField(max_length=100, blank=True)
    enabled: models.BooleanField[bool] = models.BooleanField(default=True)
    create_slot: models.BooleanField[bool] = models.BooleanField(default=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["database", "name"]
        verbose_name = "Postgres Subscription"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["database", "name"],
                name="netbox_database_pgsubscription_unique_database_name",
            ),
        )

    def __str__(self) -> str:
        return f"{self.database}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgressubscription", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        _validate_postgres_server(self.database.server if self.database_id else None)
        _validate_openbao_ref(self.connection_ref, "connection_ref")


class PostgresTablespace(NetBoxModel):
    """A PostgreSQL tablespace owned by one server."""

    server_id: int
    server: models.ForeignKey[DatabaseServer] = models.ForeignKey(
        DatabaseServer, on_delete=models.CASCADE, related_name="tablespaces"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    location: models.CharField[str] = models.CharField(max_length=255)
    owner: models.CharField[str] = models.CharField(max_length=100, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["server", "name"]
        verbose_name = "Postgres Tablespace"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["server", "name"], name="netbox_database_pgtablespace_unique_server_name"),
        )

    def __str__(self) -> str:
        return f"{self.server.name}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgrestablespace", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        _validate_postgres_server(self.server if self.server_id else None)


class PostgresExtension(NetBoxModel):
    """An extension installed in one PostgreSQL database."""

    database_id: int
    database: models.ForeignKey[Database] = models.ForeignKey(
        Database, on_delete=models.CASCADE, related_name="postgres_extensions"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    schema: models.CharField[str] = models.CharField(max_length=100, blank=True)
    version: models.CharField[str] = models.CharField(max_length=64, blank=True)

    class Meta:
        ordering: ClassVar[list[str]] = ["database", "name"]
        verbose_name = "Postgres Extension"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["database", "name"], name="netbox_database_pgextension_unique_database_name"
            ),
        )

    def __str__(self) -> str:
        return f"{self.database}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgresextension", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        _validate_postgres_server(self.database.server if self.database_id else None)


class PostgresReplicationSlot(NetBoxModel):
    """A standalone physical or logical PostgreSQL replication slot."""

    server_id: int
    server: models.ForeignKey[DatabaseServer] = models.ForeignKey(
        DatabaseServer, on_delete=models.CASCADE, related_name="replication_slots"
    )
    name: models.CharField[str] = models.CharField(max_length=100)
    slot_type: models.CharField[str] = models.CharField(max_length=16, choices=PostgresSlotTypeChoices)
    plugin: models.CharField[str] = models.CharField(
        max_length=100, blank=True, help_text="Logical decoding plugin; blank for physical slots."
    )
    temporary: models.BooleanField[bool] = models.BooleanField(default=False)

    class Meta:
        ordering: ClassVar[list[str]] = ["server", "name"]
        verbose_name = "Postgres Replication Slot"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(fields=["server", "name"], name="netbox_database_pgslot_unique_server_name"),
        )

    def __str__(self) -> str:
        return f"{self.server.name}: {self.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgresreplicationslot", args=[self.pk])

    def get_slot_type_color(self) -> str | None:
        return PostgresSlotTypeChoices.colors.get(self.slot_type)

    def clean(self) -> None:
        super().clean()
        _validate_postgres_server(self.server if self.server_id else None)
        if self.slot_type == PostgresSlotTypeChoices.PHYSICAL and self.plugin:
            raise ValidationError("A physical replication slot cannot declare a logical decoding plugin.")


class RedisAclUser(NetBoxModel):
    """A Redis/Valkey ACL user. Credential material stays in OpenBao."""

    server_id: int
    server: models.ForeignKey[DatabaseServer] = models.ForeignKey(
        DatabaseServer, on_delete=models.CASCADE, related_name="redis_acl_users"
    )
    username: models.CharField[str] = models.CharField(max_length=100)
    enabled: models.BooleanField[bool] = models.BooleanField(default=True)
    credential_ref: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="OpenBao path for the ACL password."
    )
    key_patterns: ArrayField[list[str]] = ArrayField(models.CharField(max_length=255), blank=True, default=list)
    channel_patterns: ArrayField[list[str]] = ArrayField(models.CharField(max_length=255), blank=True, default=list)
    commands: ArrayField[list[str]] = ArrayField(models.CharField(max_length=100), blank=True, default=list)

    class Meta:
        ordering: ClassVar[list[str]] = ["server", "username"]
        verbose_name = "Redis ACL User"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["server", "username"],
                name="netbox_database_redisacluser_unique_server_username",
            ),
        )

    def __str__(self) -> str:
        return f"{self.server.name}: {self.username}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:redisacluser", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine not in REDIS_FAMILY_ENGINES:
            raise ValidationError("A Redis ACL user requires a Redis or Valkey server engine.")
        _validate_openbao_ref(self.credential_ref, "credential_ref")


class GaleraCluster(NetBoxModel):
    """A MariaDB/MySQL Galera (write-set) synchronous cluster. Models the database-native
    multi-primary replication that ``netbox_services.HAMirror`` (async fail-over pairing) cannot
    express — the two are complementary, not duplicates."""

    name: models.CharField[str] = models.CharField(max_length=100, unique=True)
    sst_method: models.CharField[str] = models.CharField(
        max_length=16, choices=GaleraSSTMethodChoices, default=GaleraSSTMethodChoices.MARIABACKUP
    )
    cluster_address: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="gcomm:// cluster address (blank on the bootstrap)."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "Galera Cluster"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:galeracluster", args=[self.pk])

    def get_sst_method_color(self) -> str | None:
        return GaleraSSTMethodChoices.colors.get(self.sst_method)


class GaleraNode(NetBoxModel):
    """A server's membership in a Galera cluster. The server must be a MySQL-family engine
    (:meth:`clean`). ``is_bootstrap`` marks the node that starts the cluster; ``segment`` groups
    nodes for WAN-optimized replication."""

    cluster_id: int
    cluster: models.ForeignKey[GaleraCluster] = models.ForeignKey(
        GaleraCluster, on_delete=models.CASCADE, related_name="nodes"
    )
    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="galera_node"
    )
    node_address: models.CharField[str] = models.CharField(
        max_length=255, help_text="wsrep_node_address for this member."
    )
    is_bootstrap: models.BooleanField[bool] = models.BooleanField(default=False)
    segment: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        default=0, help_text="gmcast.segment for WAN grouping."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["cluster", "node_address"]
        verbose_name = "Galera Node"

    def __str__(self) -> str:
        return f"{self.cluster.name}: {self.server.name}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:galeranode", args=[self.pk])

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine not in MYSQL_FAMILY_ENGINES:
            raise ValidationError("A Galera node requires a MariaDB or MySQL server engine.")


class WsrepTuning(NetBoxModel):
    """Typed, per-node Galera provider tuning. NULL leaves each wsrep/gcache default untouched."""

    node_id: int
    node: models.OneToOneField[GaleraNode] = models.OneToOneField(
        GaleraNode, on_delete=models.CASCADE, related_name="wsrep_tuning"
    )
    slave_threads: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(
        null=True, blank=True, help_text="wsrep_slave_threads"
    )
    fc_limit: models.PositiveIntegerField[int | None] = models.PositiveIntegerField(
        null=True, blank=True, help_text="gcs.fc_limit"
    )
    fc_factor: models.DecimalField[Decimal | None] = models.DecimalField(
        max_digits=5, decimal_places=4, null=True, blank=True, help_text="gcs.fc_factor"
    )
    gcache_size: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="gcache.size"
    )
    gcache_page_size: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="gcache.page_size"
    )
    gcache_recover: models.BooleanField[bool | None] = models.BooleanField(
        null=True, blank=True, help_text="gcache.recover"
    )
    evs_keepalive_period: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="evs.keepalive_period"
    )
    evs_suspect_timeout: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="evs.suspect_timeout"
    )
    evs_inactive_timeout: models.CharField[str | None] = models.CharField(
        max_length=32, null=True, blank=True, help_text="evs.inactive_timeout"
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["node"]
        verbose_name = "wsrep Tuning"

    def __str__(self) -> str:
        return f"wsrep tuning: {self.node}"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:wsreptuning", args=[self.pk])


class PostgresCluster(NetBoxModel):
    """A PostgreSQL high-availability cluster. ``ha_mode`` selects the orchestrator (Patroni /
    repmgr / bare streaming); ``dcs_reference`` names the distributed config store (etcd/consul)
    for Patroni; ``synchronous`` toggles synchronous_commit-backed standbys."""

    name: models.CharField[str] = models.CharField(max_length=100, unique=True)
    ha_mode: models.CharField[str] = models.CharField(max_length=16, choices=PostgresHAModeChoices)
    dcs_reference: models.CharField[str] = models.CharField(
        max_length=255, blank=True, help_text="DCS name/endpoint (etcd/consul) — Patroni."
    )
    synchronous: models.BooleanField[bool] = models.BooleanField(default=False, help_text="Use synchronous standbys.")

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "Postgres Cluster"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgrescluster", args=[self.pk])

    def get_ha_mode_color(self) -> str | None:
        return PostgresHAModeChoices.colors.get(self.ha_mode)


class PostgresClusterNode(NetBoxModel):
    """A server's membership in a PostgreSQL cluster. The server must be a PostgreSQL engine
    (:meth:`clean`). ``role`` is the replication role; ``replication_slot`` names the slot the
    primary keeps for this standby; ``is_synchronous_standby`` marks a member of the sync set."""

    cluster_id: int
    cluster: models.ForeignKey[PostgresCluster] = models.ForeignKey(
        PostgresCluster, on_delete=models.CASCADE, related_name="nodes"
    )
    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="postgres_cluster_node"
    )
    role: models.CharField[str] = models.CharField(max_length=16, choices=PostgresRoleChoices)
    replication_slot: models.CharField[str] = models.CharField(max_length=100, blank=True)
    is_synchronous_standby: models.BooleanField[bool] = models.BooleanField(default=False)

    class Meta:
        ordering: ClassVar[list[str]] = ["cluster", "role", "server"]
        verbose_name = "Postgres Cluster Node"

    def __str__(self) -> str:
        return f"{self.cluster.name}: {self.server.name} ({self.role})"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:postgresclusternode", args=[self.pk])

    def get_role_color(self) -> str | None:
        return PostgresRoleChoices.colors.get(self.role)

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine != DatabaseEngineChoices.POSTGRESQL:
            raise ValidationError("A Postgres cluster node requires a PostgreSQL server engine.")


class MariaDBReplication(NetBoxModel):
    """A MariaDB/MySQL binlog-replication group — the database-native async/semi-sync replication
    that ``netbox_services.HAMirror`` (service-level fail-over pairing) cannot express, and that
    Galera (synchronous write-set) is not. ``topology`` is one-way (master-slave) or bidirectional
    (master-master); ``sync_mode`` selects async vs semi-synchronous durability; ``gtid`` toggles
    GTID-based positioning; ``ssl`` requires TLS on the replication channel."""

    name: models.CharField[str] = models.CharField(max_length=100, unique=True)
    topology: models.CharField[str] = models.CharField(max_length=16, choices=MariaDBReplicationTopologyChoices)
    sync_mode: models.CharField[str] = models.CharField(
        max_length=16,
        choices=MariaDBReplicationSyncChoices,
        default=MariaDBReplicationSyncChoices.ASYNC,
    )
    gtid: models.BooleanField[bool] = models.BooleanField(
        default=True, help_text="GTID-based replication (vs binlog file/position)."
    )
    ssl: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Require TLS on the replication channel."
    )
    seeded: models.BooleanField[bool] = models.BooleanField(
        default=False,
        help_text="Every node holds the primary's data (seed restore done), so replication may be started.",
    )
    fleet_managed: models.BooleanField[bool] = models.BooleanField(
        default=True,
        help_text="Realized by the shared WordPress replication fleet; false for a group with its own dedicated config.",
    )
    pair_label: models.CharField[str] = models.CharField(
        max_length=64,
        blank=True,
        default="",
        help_text="Label the realizer gives the group; it names the replication account (repl_<label>). Empty: derived from the name.",
    )
    bind_address: models.GenericIPAddressField[str | None] = models.GenericIPAddressField(
        null=True,
        blank=True,
        help_text="Listen address written into each node's replication config. NULL: the line is omitted (bind managed elsewhere).",
    )
    binlog_expire_days: models.PositiveSmallIntegerField[int | None] = models.PositiveSmallIntegerField(
        null=True,
        blank=True,
        validators=[MinValueValidator(1)],
        help_text="Days of binary logs each node keeps. NULL: the engine realizer's default.",
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["name"]
        verbose_name = "MariaDB Replication"

    def __str__(self) -> str:
        return self.name

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:mariadbreplication", args=[self.pk])

    def get_topology_color(self) -> str | None:
        return MariaDBReplicationTopologyChoices.colors.get(self.topology)

    def get_sync_mode_color(self) -> str | None:
        return MariaDBReplicationSyncChoices.colors.get(self.sync_mode)


class MariaDBReplicationNode(NetBoxModel):
    """A server's membership in a MariaDB replication group. The server must be a MySQL-family
    engine (:meth:`clean`). ``mariadb_server_id`` is the MariaDB ``server_id`` system variable
    (unique within the group); ``role`` is the node's position (``co-primary`` for a writable
    master-master node); ``read_only`` marks a replica that rejects direct client writes."""

    replication: models.ForeignKey[MariaDBReplication] = models.ForeignKey(
        MariaDBReplication, on_delete=models.CASCADE, related_name="nodes"
    )
    server_id: int
    server: models.OneToOneField[DatabaseServer] = models.OneToOneField(
        DatabaseServer, on_delete=models.CASCADE, related_name="mariadb_replication_node"
    )
    mariadb_server_id: models.PositiveIntegerField[int] = models.PositiveIntegerField(
        help_text="MariaDB server_id (unique within the group)."
    )
    role: models.CharField[str] = models.CharField(max_length=16, choices=MariaDBReplicationRoleChoices)
    read_only: models.BooleanField[bool] = models.BooleanField(
        default=False, help_text="Replica rejects direct client writes."
    )

    class Meta:
        ordering: ClassVar[list[str]] = ["replication", "role", "server"]
        verbose_name = "MariaDB Replication Node"
        constraints: ClassVar[tuple[models.BaseConstraint, ...]] = (
            models.UniqueConstraint(
                fields=["replication", "mariadb_server_id"],
                name="unique_replication_mariadb_server_id",
            ),
        )

    def __str__(self) -> str:
        return f"{self.replication.name}: {self.server.name} ({self.role})"

    def get_absolute_url(self) -> str:
        return reverse("plugins:netbox_database:mariadbreplicationnode", args=[self.pk])

    def get_role_color(self) -> str | None:
        return MariaDBReplicationRoleChoices.colors.get(self.role)

    def clean(self) -> None:
        super().clean()
        if self.server_id and self.server.engine not in MYSQL_FAMILY_ENGINES:
            raise ValidationError("A MariaDB replication node requires a MariaDB or MySQL server engine.")
