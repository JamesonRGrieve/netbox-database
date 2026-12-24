# SPDX-License-Identifier: AGPL-3.0-or-later
from collections.abc import Sequence

import django_tables2 as tables
from django.db.models import Model
from netbox.tables import NetBoxTable, columns

from .models import (
    Database,
    DatabaseGrant,
    DatabaseServer,
    DatabaseUser,
    GaleraCluster,
    GaleraNode,
    MariaDBConfig,
    MariaDBReplication,
    MariaDBReplicationNode,
    MongoDBConfig,
    MosquittoConfig,
    PostgresCluster,
    PostgresClusterNode,
    PostgresConfig,
    PostgresExtension,
    PostgresPublication,
    PostgresReplicationSlot,
    PostgresSubscription,
    PostgresTablespace,
    RedisAclUser,
    RedisConfig,
    WsrepTuning,
)

# An empty list shows the table's dash, like a missing value.
NO_ITEMS = (None, "", list[str]())


class DatabaseServerTable(NetBoxTable):
    name: tables.Column = tables.Column(linkify=True)
    engine: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    device: tables.Column = tables.Column(linkify=True)
    virtual_machine: tables.Column = tables.Column(linkify=True)
    service_instance: tables.Column = tables.Column(linkify=True)
    on_zfs: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:databaseserver_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = DatabaseServer
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "engine",
            "version",
            "port",
            "listen_address",
            "data_dir",
            "on_zfs",
            "device",
            "virtual_machine",
            "service_instance",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "engine", "version", "port", "device", "virtual_machine")


class MariaDBConfigTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    innodb_doublewrite: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:mariadbconfig_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MariaDBConfig
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "innodb_buffer_pool_size",
            "max_connections",
            "character_set_server",
            "collation_server",
            "innodb_doublewrite",
            "innodb_flush_method",
            "bind_address",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "id",
            "server",
            "innodb_buffer_pool_size",
            "max_connections",
            "character_set_server",
        )


class PostgresConfigTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    wal_init_zero: columns.BooleanColumn = columns.BooleanColumn()
    wal_recycle: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgresconfig_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresConfig
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "shared_buffers",
            "effective_cache_size",
            "work_mem",
            "maintenance_work_mem",
            "max_connections",
            "wal_init_zero",
            "wal_recycle",
            "password_encryption",
            "listen_addresses",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "id",
            "server",
            "shared_buffers",
            "effective_cache_size",
            "max_connections",
        )


class MongoDBConfigTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    storage_engine: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    auth_enabled: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:mongodbconfig_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MongoDBConfig
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "storage_engine",
            "cache_size_gb",
            "repl_set_name",
            "bind_ip",
            "auth_enabled",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "server", "storage_engine", "cache_size_gb", "repl_set_name")


class RedisConfigTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    maxmemory_policy: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    appendonly: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:redisconfig_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = RedisConfig
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "maxmemory",
            "maxmemory_policy",
            "appendonly",
            "save_rule",
            "databases",
            "requirepass_ref",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "server", "maxmemory", "maxmemory_policy", "appendonly")


class MosquittoConfigTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    persistence: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    allow_anonymous: columns.BooleanColumn = columns.BooleanColumn()
    tls_enabled: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:mosquittoconfig_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MosquittoConfig
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "persistence",
            "allow_anonymous",
            "max_connections",
            "password_file_ref",
            "tls_enabled",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "server", "persistence", "allow_anonymous", "tls_enabled")


class DatabaseTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:database_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = Database
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "name",
            "owner",
            "charset",
            "collation",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("server", "name", "owner", "charset")


class DatabaseUserTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    username: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:databaseuser_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = DatabaseUser
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "username",
            "host_scope",
            "credential_ref",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("server", "username", "host_scope", "credential_ref")


class DatabaseGrantTable(NetBoxTable):
    user: tables.Column = tables.Column(linkify=True)
    database: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:databasegrant_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = DatabaseGrant
        fields: Sequence[str] = (
            "pk",
            "id",
            "user",
            "database",
            "privileges",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "user", "database", "privileges")


class PostgresPublicationTable(NetBoxTable):
    database: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    all_tables: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgrespublication_list")
    tables: columns.ArrayColumn = columns.ArrayColumn(empty_values=NO_ITEMS)

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresPublication
        fields: Sequence[str] = (
            "pk",
            "id",
            "database",
            "name",
            "all_tables",
            "tables",
            "publish_insert",
            "publish_update",
            "publish_delete",
            "publish_truncate",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("database", "name", "all_tables", "tables")


class PostgresSubscriptionTable(NetBoxTable):
    database: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    enabled: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgressubscription_list")
    publications: columns.ArrayColumn = columns.ArrayColumn(empty_values=NO_ITEMS)

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresSubscription
        fields: Sequence[str] = (
            "pk",
            "id",
            "database",
            "name",
            "connection_ref",
            "publications",
            "slot_name",
            "enabled",
            "create_slot",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("database", "name", "publications", "slot_name", "enabled")


class PostgresTablespaceTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgrestablespace_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresTablespace
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "name",
            "location",
            "owner",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("server", "name", "location", "owner")


class PostgresExtensionTable(NetBoxTable):
    database: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgresextension_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresExtension
        fields: Sequence[str] = (
            "pk",
            "id",
            "database",
            "name",
            "schema",
            "version",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("database", "name", "schema", "version")


class PostgresReplicationSlotTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    name: tables.Column = tables.Column(linkify=True)
    slot_type: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    temporary: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgresreplicationslot_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresReplicationSlot
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "name",
            "slot_type",
            "plugin",
            "temporary",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("server", "name", "slot_type", "plugin", "temporary")


class RedisAclUserTable(NetBoxTable):
    server: tables.Column = tables.Column(linkify=True)
    username: tables.Column = tables.Column(linkify=True)
    enabled: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:redisacluser_list")
    key_patterns: columns.ArrayColumn = columns.ArrayColumn(empty_values=NO_ITEMS)
    channel_patterns: columns.ArrayColumn = columns.ArrayColumn(empty_values=NO_ITEMS)
    commands: columns.ArrayColumn = columns.ArrayColumn(empty_values=NO_ITEMS)

    class Meta(NetBoxTable.Meta):
        model: type[Model] = RedisAclUser
        fields: Sequence[str] = (
            "pk",
            "id",
            "server",
            "username",
            "enabled",
            "credential_ref",
            "key_patterns",
            "channel_patterns",
            "commands",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("server", "username", "enabled", "key_patterns", "commands")


class GaleraClusterTable(NetBoxTable):
    name: tables.Column = tables.Column(linkify=True)
    sst_method: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:galeracluster_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = GaleraCluster
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "sst_method",
            "cluster_address",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "sst_method", "cluster_address")


class GaleraNodeTable(NetBoxTable):
    cluster: tables.Column = tables.Column(linkify=True)
    server: tables.Column = tables.Column(linkify=True)
    is_bootstrap: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:galeranode_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = GaleraNode
        fields: Sequence[str] = (
            "pk",
            "id",
            "cluster",
            "server",
            "node_address",
            "is_bootstrap",
            "segment",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "cluster", "server", "node_address", "is_bootstrap")


class WsrepTuningTable(NetBoxTable):
    node: tables.Column = tables.Column(linkify=True)
    gcache_recover: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:wsreptuning_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = WsrepTuning
        fields: Sequence[str] = (
            "pk",
            "id",
            "node",
            "slave_threads",
            "fc_limit",
            "fc_factor",
            "gcache_size",
            "gcache_page_size",
            "gcache_recover",
            "evs_keepalive_period",
            "evs_suspect_timeout",
            "evs_inactive_timeout",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "id",
            "node",
            "slave_threads",
            "fc_limit",
            "gcache_size",
            "gcache_recover",
        )


class PostgresClusterTable(NetBoxTable):
    name: tables.Column = tables.Column(linkify=True)
    ha_mode: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    synchronous: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgrescluster_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresCluster
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "ha_mode",
            "dcs_reference",
            "synchronous",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("name", "ha_mode", "dcs_reference", "synchronous")


class PostgresClusterNodeTable(NetBoxTable):
    cluster: tables.Column = tables.Column(linkify=True)
    server: tables.Column = tables.Column(linkify=True)
    role: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    is_synchronous_standby: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:postgresclusternode_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = PostgresClusterNode
        fields: Sequence[str] = (
            "pk",
            "id",
            "cluster",
            "server",
            "role",
            "replication_slot",
            "is_synchronous_standby",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "cluster", "server", "role", "is_synchronous_standby")


class MariaDBReplicationTable(NetBoxTable):
    name: tables.Column = tables.Column(linkify=True)
    topology: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    sync_mode: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    gtid: columns.BooleanColumn = columns.BooleanColumn()
    ssl: columns.BooleanColumn = columns.BooleanColumn()
    seeded: columns.BooleanColumn = columns.BooleanColumn()
    fleet_managed: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:mariadbreplication_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MariaDBReplication
        fields: Sequence[str] = (
            "pk",
            "id",
            "name",
            "topology",
            "sync_mode",
            "gtid",
            "ssl",
            "seeded",
            "fleet_managed",
            "pair_label",
            "bind_address",
            "binlog_expire_days",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = (
            "name",
            "topology",
            "sync_mode",
            "gtid",
            "seeded",
            "fleet_managed",
        )


class MariaDBReplicationNodeTable(NetBoxTable):
    replication: tables.Column = tables.Column(linkify=True)
    server: tables.Column = tables.Column(linkify=True)
    role: columns.ChoiceFieldColumn = columns.ChoiceFieldColumn()
    read_only: columns.BooleanColumn = columns.BooleanColumn()
    tags: columns.TagColumn = columns.TagColumn(url_name="plugins:netbox_database:mariadbreplicationnode_list")

    class Meta(NetBoxTable.Meta):
        model: type[Model] = MariaDBReplicationNode
        fields: Sequence[str] = (
            "pk",
            "id",
            "replication",
            "server",
            "mariadb_server_id",
            "role",
            "read_only",
            "tags",
            "created",
            "last_updated",
        )
        default_columns: Sequence[str] = ("id", "replication", "server", "mariadb_server_id", "role", "read_only")
