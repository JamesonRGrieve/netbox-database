# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.api.viewsets import NetBoxModelViewSet

from .. import filtersets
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
from .serializers import (
    DatabaseGrantSerializer,
    DatabaseSerializer,
    DatabaseServerSerializer,
    DatabaseUserSerializer,
    GaleraClusterSerializer,
    GaleraNodeSerializer,
    MariaDBConfigSerializer,
    MariaDBReplicationNodeSerializer,
    MariaDBReplicationSerializer,
    MongoDBConfigSerializer,
    MosquittoConfigSerializer,
    PostgresClusterNodeSerializer,
    PostgresClusterSerializer,
    PostgresConfigSerializer,
    PostgresExtensionSerializer,
    PostgresPublicationSerializer,
    PostgresReplicationSlotSerializer,
    PostgresSubscriptionSerializer,
    PostgresTablespaceSerializer,
    RedisAclUserSerializer,
    RedisConfigSerializer,
    WsrepTuningSerializer,
)

if TYPE_CHECKING:
    from django.db.models import QuerySet
    from rest_framework.serializers import BaseSerializer


class DatabaseServerViewSet(NetBoxModelViewSet):
    queryset: QuerySet[DatabaseServer] = DatabaseServer.objects.prefetch_related(
        "device", "virtual_machine", "service_instance", "tags"
    )
    serializer_class: type[BaseSerializer] | None = DatabaseServerSerializer
    filterset_class = filtersets.DatabaseServerFilterSet


class MariaDBConfigViewSet(NetBoxModelViewSet):
    queryset: QuerySet[MariaDBConfig] = MariaDBConfig.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = MariaDBConfigSerializer
    filterset_class = filtersets.MariaDBConfigFilterSet


class PostgresConfigViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresConfig] = PostgresConfig.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresConfigSerializer
    filterset_class = filtersets.PostgresConfigFilterSet


class MongoDBConfigViewSet(NetBoxModelViewSet):
    queryset: QuerySet[MongoDBConfig] = MongoDBConfig.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = MongoDBConfigSerializer
    filterset_class = filtersets.MongoDBConfigFilterSet


class RedisConfigViewSet(NetBoxModelViewSet):
    queryset: QuerySet[RedisConfig] = RedisConfig.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = RedisConfigSerializer
    filterset_class = filtersets.RedisConfigFilterSet


class MosquittoConfigViewSet(NetBoxModelViewSet):
    queryset: QuerySet[MosquittoConfig] = MosquittoConfig.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = MosquittoConfigSerializer
    filterset_class = filtersets.MosquittoConfigFilterSet


class DatabaseViewSet(NetBoxModelViewSet):
    queryset: QuerySet[Database] = Database.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = DatabaseSerializer
    filterset_class = filtersets.DatabaseFilterSet


class DatabaseUserViewSet(NetBoxModelViewSet):
    queryset: QuerySet[DatabaseUser] = DatabaseUser.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = DatabaseUserSerializer
    filterset_class = filtersets.DatabaseUserFilterSet


class DatabaseGrantViewSet(NetBoxModelViewSet):
    queryset: QuerySet[DatabaseGrant] = DatabaseGrant.objects.prefetch_related("user", "database", "tags")
    serializer_class: type[BaseSerializer] | None = DatabaseGrantSerializer
    filterset_class = filtersets.DatabaseGrantFilterSet


class PostgresPublicationViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresPublication] = PostgresPublication.objects.prefetch_related("database", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresPublicationSerializer
    filterset_class = filtersets.PostgresPublicationFilterSet


class PostgresSubscriptionViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresSubscription] = PostgresSubscription.objects.prefetch_related("database", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresSubscriptionSerializer
    filterset_class = filtersets.PostgresSubscriptionFilterSet


class PostgresTablespaceViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresTablespace] = PostgresTablespace.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresTablespaceSerializer
    filterset_class = filtersets.PostgresTablespaceFilterSet


class PostgresExtensionViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresExtension] = PostgresExtension.objects.prefetch_related("database", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresExtensionSerializer
    filterset_class = filtersets.PostgresExtensionFilterSet


class PostgresReplicationSlotViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresReplicationSlot] = PostgresReplicationSlot.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresReplicationSlotSerializer
    filterset_class = filtersets.PostgresReplicationSlotFilterSet


class RedisAclUserViewSet(NetBoxModelViewSet):
    queryset: QuerySet[RedisAclUser] = RedisAclUser.objects.prefetch_related("server", "tags")
    serializer_class: type[BaseSerializer] | None = RedisAclUserSerializer
    filterset_class = filtersets.RedisAclUserFilterSet


class GaleraClusterViewSet(NetBoxModelViewSet):
    queryset: QuerySet[GaleraCluster] = GaleraCluster.objects.prefetch_related("tags")
    serializer_class: type[BaseSerializer] | None = GaleraClusterSerializer
    filterset_class = filtersets.GaleraClusterFilterSet


class GaleraNodeViewSet(NetBoxModelViewSet):
    queryset: QuerySet[GaleraNode] = GaleraNode.objects.prefetch_related("cluster", "server", "tags")
    serializer_class: type[BaseSerializer] | None = GaleraNodeSerializer
    filterset_class = filtersets.GaleraNodeFilterSet


class WsrepTuningViewSet(NetBoxModelViewSet):
    queryset: QuerySet[WsrepTuning] = WsrepTuning.objects.prefetch_related("node", "tags")
    serializer_class: type[BaseSerializer] | None = WsrepTuningSerializer
    filterset_class = filtersets.WsrepTuningFilterSet


class PostgresClusterViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresCluster] = PostgresCluster.objects.prefetch_related("tags")
    serializer_class: type[BaseSerializer] | None = PostgresClusterSerializer
    filterset_class = filtersets.PostgresClusterFilterSet


class PostgresClusterNodeViewSet(NetBoxModelViewSet):
    queryset: QuerySet[PostgresClusterNode] = PostgresClusterNode.objects.prefetch_related("cluster", "server", "tags")
    serializer_class: type[BaseSerializer] | None = PostgresClusterNodeSerializer
    filterset_class = filtersets.PostgresClusterNodeFilterSet


class MariaDBReplicationViewSet(NetBoxModelViewSet):
    queryset: QuerySet[MariaDBReplication] = MariaDBReplication.objects.prefetch_related("tags")
    serializer_class: type[BaseSerializer] | None = MariaDBReplicationSerializer
    filterset_class = filtersets.MariaDBReplicationFilterSet


class MariaDBReplicationNodeViewSet(NetBoxModelViewSet):
    queryset: QuerySet[MariaDBReplicationNode] = MariaDBReplicationNode.objects.prefetch_related(
        "replication", "server", "tags"
    )
    serializer_class: type[BaseSerializer] | None = MariaDBReplicationNodeSerializer
    filterset_class = filtersets.MariaDBReplicationNodeFilterSet
