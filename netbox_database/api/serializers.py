# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import Any

from dcim.api.serializers import DeviceSerializer
from django.db.models import Model
from netbox.api.serializers import NetBoxModelSerializer
from netbox_services.api.serializers import ServiceInstanceSerializer
from rest_framework import serializers
from virtualization.api.serializers import VirtualMachineSerializer

from ..models import (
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


class DatabaseServerSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:databaseserver-detail")
    device: DeviceSerializer = DeviceSerializer(nested=True, required=False, allow_null=True)
    virtual_machine: VirtualMachineSerializer = VirtualMachineSerializer(nested=True, required=False, allow_null=True)
    service_instance: ServiceInstanceSerializer = ServiceInstanceSerializer(
        nested=True, required=False, allow_null=True
    )

    class Meta:
        model: type[Model] = DatabaseServer
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "name", "engine", "version")


class MariaDBConfigSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:mariadbconfig-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = MariaDBConfig
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "innodb_buffer_pool_size",
            "max_connections",
            "character_set_server",
            "collation_server",
            "innodb_doublewrite",
            "innodb_flush_method",
            "bind_address",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server")


class PostgresConfigSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:postgresconfig-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresConfig
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server")


class MongoDBConfigSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:mongodbconfig-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = MongoDBConfig
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "storage_engine",
            "cache_size_gb",
            "repl_set_name",
            "bind_ip",
            "auth_enabled",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server")


class RedisConfigSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:redisconfig-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = RedisConfig
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "maxmemory",
            "maxmemory_policy",
            "appendonly",
            "save_rule",
            "databases",
            "requirepass_ref",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server")


class MosquittoConfigSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:mosquittoconfig-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = MosquittoConfig
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "persistence",
            "allow_anonymous",
            "max_connections",
            "password_file_ref",
            "tls_enabled",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server")


class DatabaseSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:database-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = Database
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "name",
            "owner",
            "charset",
            "collation",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server", "name")


class DatabaseUserSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:databaseuser-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = DatabaseUser
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "username",
            "host_scope",
            "credential_ref",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server", "username")


class DatabaseGrantSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:databasegrant-detail")
    user: DatabaseUserSerializer = DatabaseUserSerializer(nested=True)
    database: DatabaseSerializer = DatabaseSerializer(nested=True)

    class Meta:
        model: type[Model] = DatabaseGrant
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "user",
            "database",
            "privileges",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "user", "database")


class PostgresPublicationSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgrespublication-detail"
    )
    database: DatabaseSerializer = DatabaseSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresPublication
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "database",
            "name",
            "all_tables",
            "tables",
            "publish_insert",
            "publish_update",
            "publish_delete",
            "publish_truncate",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "database", "name", "all_tables")


class PostgresSubscriptionSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgressubscription-detail"
    )
    database: DatabaseSerializer = DatabaseSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresSubscription
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "database",
            "name",
            "connection_ref",
            "publications",
            "slot_name",
            "enabled",
            "create_slot",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "database", "name", "enabled")


class PostgresTablespaceSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgrestablespace-detail"
    )
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresTablespace
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "name",
            "location",
            "owner",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server", "name")


class PostgresExtensionSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgresextension-detail"
    )
    database: DatabaseSerializer = DatabaseSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresExtension
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "database",
            "name",
            "schema",
            "version",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "database", "name", "version")


class PostgresReplicationSlotSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgresreplicationslot-detail"
    )
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresReplicationSlot
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "name",
            "slot_type",
            "plugin",
            "temporary",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server", "name", "slot_type")


class RedisAclUserSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:redisacluser-detail")
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = RedisAclUser
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "server",
            "username",
            "enabled",
            "credential_ref",
            "key_patterns",
            "channel_patterns",
            "commands",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "server", "username", "enabled")


class GaleraClusterSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:galeracluster-detail")

    class Meta:
        model: type[Model] = GaleraCluster
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "name",
            "sst_method",
            "cluster_address",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "name", "sst_method")


class GaleraNodeSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:galeranode-detail")
    cluster: GaleraClusterSerializer = GaleraClusterSerializer(nested=True)
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = GaleraNode
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "cluster",
            "server",
            "node_address",
            "is_bootstrap",
            "segment",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "cluster", "server")


class WsrepTuningSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:wsreptuning-detail")
    node: GaleraNodeSerializer = GaleraNodeSerializer(nested=True)

    class Meta:
        model: type[Model] = WsrepTuning
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "node")


class PostgresClusterSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(view_name="plugins-api:netbox_database-api:postgrescluster-detail")

    class Meta:
        model: type[Model] = PostgresCluster
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "name",
            "ha_mode",
            "dcs_reference",
            "synchronous",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "name", "ha_mode")


class PostgresClusterNodeSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:postgresclusternode-detail"
    )
    cluster: PostgresClusterSerializer = PostgresClusterSerializer(nested=True)
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = PostgresClusterNode
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "cluster",
            "server",
            "role",
            "replication_slot",
            "is_synchronous_standby",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "cluster", "server", "role")


class MariaDBReplicationSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:mariadbreplication-detail"
    )

    class Meta:
        model: type[Model] = MariaDBReplication
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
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
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "name", "topology")


class MariaDBReplicationNodeSerializer(NetBoxModelSerializer):
    url: Any = serializers.HyperlinkedIdentityField(
        view_name="plugins-api:netbox_database-api:mariadbreplicationnode-detail"
    )
    replication: MariaDBReplicationSerializer = MariaDBReplicationSerializer(nested=True)
    server: DatabaseServerSerializer = DatabaseServerSerializer(nested=True)

    class Meta:
        model: type[Model] = MariaDBReplicationNode
        fields: tuple[str, ...] = (
            "id",
            "url",
            "display",
            "replication",
            "server",
            "mariadb_server_id",
            "role",
            "read_only",
            "tags",
            "custom_fields",
            "created",
            "last_updated",
        )
        brief_fields: tuple[str, ...] = ("id", "url", "display", "replication", "server", "role")
