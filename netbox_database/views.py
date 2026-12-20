# SPDX-License-Identifier: AGPL-3.0-or-later
from __future__ import annotations

from typing import TYPE_CHECKING

from netbox.views import generic

from . import filtersets, forms, models, tables
from .detail import GenericDetailView

if TYPE_CHECKING:
    from django.db.models import QuerySet


class DatabaseServerView(GenericDetailView):
    queryset: QuerySet[models.DatabaseServer] = models.DatabaseServer.objects.all()


class DatabaseServerListView(generic.ObjectListView):
    queryset: QuerySet[models.DatabaseServer] = models.DatabaseServer.objects.all()
    table = tables.DatabaseServerTable
    filterset = filtersets.DatabaseServerFilterSet
    filterset_form = forms.DatabaseServerFilterForm


class DatabaseServerEditView(generic.ObjectEditView):
    queryset: QuerySet[models.DatabaseServer] = models.DatabaseServer.objects.all()
    form = forms.DatabaseServerForm


class DatabaseServerDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.DatabaseServer] = models.DatabaseServer.objects.all()


class DatabaseServerBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.DatabaseServer] = models.DatabaseServer.objects.all()
    table = tables.DatabaseServerTable


class MariaDBConfigView(GenericDetailView):
    queryset: QuerySet[models.MariaDBConfig] = models.MariaDBConfig.objects.all()


class MariaDBConfigListView(generic.ObjectListView):
    queryset: QuerySet[models.MariaDBConfig] = models.MariaDBConfig.objects.all()
    table = tables.MariaDBConfigTable
    filterset = filtersets.MariaDBConfigFilterSet
    filterset_form = forms.MariaDBConfigFilterForm


class MariaDBConfigEditView(generic.ObjectEditView):
    queryset: QuerySet[models.MariaDBConfig] = models.MariaDBConfig.objects.all()
    form = forms.MariaDBConfigForm


class MariaDBConfigDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.MariaDBConfig] = models.MariaDBConfig.objects.all()


class MariaDBConfigBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.MariaDBConfig] = models.MariaDBConfig.objects.all()
    table = tables.MariaDBConfigTable


class PostgresConfigView(GenericDetailView):
    queryset: QuerySet[models.PostgresConfig] = models.PostgresConfig.objects.all()


class PostgresConfigListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresConfig] = models.PostgresConfig.objects.all()
    table = tables.PostgresConfigTable
    filterset = filtersets.PostgresConfigFilterSet
    filterset_form = forms.PostgresConfigFilterForm


class PostgresConfigEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresConfig] = models.PostgresConfig.objects.all()
    form = forms.PostgresConfigForm


class PostgresConfigDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresConfig] = models.PostgresConfig.objects.all()


class PostgresConfigBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresConfig] = models.PostgresConfig.objects.all()
    table = tables.PostgresConfigTable


class MongoDBConfigView(GenericDetailView):
    queryset: QuerySet[models.MongoDBConfig] = models.MongoDBConfig.objects.all()


class MongoDBConfigListView(generic.ObjectListView):
    queryset: QuerySet[models.MongoDBConfig] = models.MongoDBConfig.objects.all()
    table = tables.MongoDBConfigTable
    filterset = filtersets.MongoDBConfigFilterSet
    filterset_form = forms.MongoDBConfigFilterForm


class MongoDBConfigEditView(generic.ObjectEditView):
    queryset: QuerySet[models.MongoDBConfig] = models.MongoDBConfig.objects.all()
    form = forms.MongoDBConfigForm


class MongoDBConfigDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.MongoDBConfig] = models.MongoDBConfig.objects.all()


class MongoDBConfigBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.MongoDBConfig] = models.MongoDBConfig.objects.all()
    table = tables.MongoDBConfigTable


class RedisConfigView(GenericDetailView):
    queryset: QuerySet[models.RedisConfig] = models.RedisConfig.objects.all()


class RedisConfigListView(generic.ObjectListView):
    queryset: QuerySet[models.RedisConfig] = models.RedisConfig.objects.all()
    table = tables.RedisConfigTable
    filterset = filtersets.RedisConfigFilterSet
    filterset_form = forms.RedisConfigFilterForm


class RedisConfigEditView(generic.ObjectEditView):
    queryset: QuerySet[models.RedisConfig] = models.RedisConfig.objects.all()
    form = forms.RedisConfigForm


class RedisConfigDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.RedisConfig] = models.RedisConfig.objects.all()


class RedisConfigBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.RedisConfig] = models.RedisConfig.objects.all()
    table = tables.RedisConfigTable


class MosquittoConfigView(GenericDetailView):
    queryset: QuerySet[models.MosquittoConfig] = models.MosquittoConfig.objects.all()


class MosquittoConfigListView(generic.ObjectListView):
    queryset: QuerySet[models.MosquittoConfig] = models.MosquittoConfig.objects.all()
    table = tables.MosquittoConfigTable
    filterset = filtersets.MosquittoConfigFilterSet
    filterset_form = forms.MosquittoConfigFilterForm


class MosquittoConfigEditView(generic.ObjectEditView):
    queryset: QuerySet[models.MosquittoConfig] = models.MosquittoConfig.objects.all()
    form = forms.MosquittoConfigForm


class MosquittoConfigDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.MosquittoConfig] = models.MosquittoConfig.objects.all()


class MosquittoConfigBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.MosquittoConfig] = models.MosquittoConfig.objects.all()
    table = tables.MosquittoConfigTable


class DatabaseView(GenericDetailView):
    queryset: QuerySet[models.Database] = models.Database.objects.all()


class DatabaseListView(generic.ObjectListView):
    queryset: QuerySet[models.Database] = models.Database.objects.all()
    table = tables.DatabaseTable
    filterset = filtersets.DatabaseFilterSet
    filterset_form = forms.DatabaseFilterForm


class DatabaseEditView(generic.ObjectEditView):
    queryset: QuerySet[models.Database] = models.Database.objects.all()
    form = forms.DatabaseForm


class DatabaseDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.Database] = models.Database.objects.all()


class DatabaseBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.Database] = models.Database.objects.all()
    table = tables.DatabaseTable


class DatabaseUserView(GenericDetailView):
    queryset: QuerySet[models.DatabaseUser] = models.DatabaseUser.objects.all()


class DatabaseUserListView(generic.ObjectListView):
    queryset: QuerySet[models.DatabaseUser] = models.DatabaseUser.objects.all()
    table = tables.DatabaseUserTable
    filterset = filtersets.DatabaseUserFilterSet
    filterset_form = forms.DatabaseUserFilterForm


class DatabaseUserEditView(generic.ObjectEditView):
    queryset: QuerySet[models.DatabaseUser] = models.DatabaseUser.objects.all()
    form = forms.DatabaseUserForm


class DatabaseUserDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.DatabaseUser] = models.DatabaseUser.objects.all()


class DatabaseUserBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.DatabaseUser] = models.DatabaseUser.objects.all()
    table = tables.DatabaseUserTable


class DatabaseGrantView(GenericDetailView):
    queryset: QuerySet[models.DatabaseGrant] = models.DatabaseGrant.objects.all()


class DatabaseGrantListView(generic.ObjectListView):
    queryset: QuerySet[models.DatabaseGrant] = models.DatabaseGrant.objects.all()
    table = tables.DatabaseGrantTable
    filterset = filtersets.DatabaseGrantFilterSet
    filterset_form = forms.DatabaseGrantFilterForm


class DatabaseGrantEditView(generic.ObjectEditView):
    queryset: QuerySet[models.DatabaseGrant] = models.DatabaseGrant.objects.all()
    form = forms.DatabaseGrantForm


class DatabaseGrantDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.DatabaseGrant] = models.DatabaseGrant.objects.all()


class DatabaseGrantBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.DatabaseGrant] = models.DatabaseGrant.objects.all()
    table = tables.DatabaseGrantTable


class PostgresPublicationView(GenericDetailView):
    queryset: QuerySet[models.PostgresPublication] = models.PostgresPublication.objects.all()


class PostgresPublicationListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresPublication] = models.PostgresPublication.objects.all()
    table = tables.PostgresPublicationTable
    filterset = filtersets.PostgresPublicationFilterSet
    filterset_form = forms.PostgresPublicationFilterForm


class PostgresPublicationEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresPublication] = models.PostgresPublication.objects.all()
    form = forms.PostgresPublicationForm


class PostgresPublicationDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresPublication] = models.PostgresPublication.objects.all()


class PostgresPublicationBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresPublication] = models.PostgresPublication.objects.all()
    table = tables.PostgresPublicationTable


class PostgresSubscriptionView(GenericDetailView):
    queryset: QuerySet[models.PostgresSubscription] = models.PostgresSubscription.objects.all()


class PostgresSubscriptionListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresSubscription] = models.PostgresSubscription.objects.all()
    table = tables.PostgresSubscriptionTable
    filterset = filtersets.PostgresSubscriptionFilterSet
    filterset_form = forms.PostgresSubscriptionFilterForm


class PostgresSubscriptionEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresSubscription] = models.PostgresSubscription.objects.all()
    form = forms.PostgresSubscriptionForm


class PostgresSubscriptionDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresSubscription] = models.PostgresSubscription.objects.all()


class PostgresSubscriptionBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresSubscription] = models.PostgresSubscription.objects.all()
    table = tables.PostgresSubscriptionTable


class PostgresTablespaceView(GenericDetailView):
    queryset: QuerySet[models.PostgresTablespace] = models.PostgresTablespace.objects.all()


class PostgresTablespaceListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresTablespace] = models.PostgresTablespace.objects.all()
    table = tables.PostgresTablespaceTable
    filterset = filtersets.PostgresTablespaceFilterSet
    filterset_form = forms.PostgresTablespaceFilterForm


class PostgresTablespaceEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresTablespace] = models.PostgresTablespace.objects.all()
    form = forms.PostgresTablespaceForm


class PostgresTablespaceDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresTablespace] = models.PostgresTablespace.objects.all()


class PostgresTablespaceBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresTablespace] = models.PostgresTablespace.objects.all()
    table = tables.PostgresTablespaceTable


class PostgresExtensionView(GenericDetailView):
    queryset: QuerySet[models.PostgresExtension] = models.PostgresExtension.objects.all()


class PostgresExtensionListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresExtension] = models.PostgresExtension.objects.all()
    table = tables.PostgresExtensionTable
    filterset = filtersets.PostgresExtensionFilterSet
    filterset_form = forms.PostgresExtensionFilterForm


class PostgresExtensionEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresExtension] = models.PostgresExtension.objects.all()
    form = forms.PostgresExtensionForm


class PostgresExtensionDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresExtension] = models.PostgresExtension.objects.all()


class PostgresExtensionBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresExtension] = models.PostgresExtension.objects.all()
    table = tables.PostgresExtensionTable


class PostgresReplicationSlotView(GenericDetailView):
    queryset: QuerySet[models.PostgresReplicationSlot] = models.PostgresReplicationSlot.objects.all()


class PostgresReplicationSlotListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresReplicationSlot] = models.PostgresReplicationSlot.objects.all()
    table = tables.PostgresReplicationSlotTable
    filterset = filtersets.PostgresReplicationSlotFilterSet
    filterset_form = forms.PostgresReplicationSlotFilterForm


class PostgresReplicationSlotEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresReplicationSlot] = models.PostgresReplicationSlot.objects.all()
    form = forms.PostgresReplicationSlotForm


class PostgresReplicationSlotDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresReplicationSlot] = models.PostgresReplicationSlot.objects.all()


class PostgresReplicationSlotBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresReplicationSlot] = models.PostgresReplicationSlot.objects.all()
    table = tables.PostgresReplicationSlotTable


class RedisAclUserView(GenericDetailView):
    queryset: QuerySet[models.RedisAclUser] = models.RedisAclUser.objects.all()


class RedisAclUserListView(generic.ObjectListView):
    queryset: QuerySet[models.RedisAclUser] = models.RedisAclUser.objects.all()
    table = tables.RedisAclUserTable
    filterset = filtersets.RedisAclUserFilterSet
    filterset_form = forms.RedisAclUserFilterForm


class RedisAclUserEditView(generic.ObjectEditView):
    queryset: QuerySet[models.RedisAclUser] = models.RedisAclUser.objects.all()
    form = forms.RedisAclUserForm


class RedisAclUserDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.RedisAclUser] = models.RedisAclUser.objects.all()


class RedisAclUserBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.RedisAclUser] = models.RedisAclUser.objects.all()
    table = tables.RedisAclUserTable


class GaleraClusterView(GenericDetailView):
    queryset: QuerySet[models.GaleraCluster] = models.GaleraCluster.objects.all()


class GaleraClusterListView(generic.ObjectListView):
    queryset: QuerySet[models.GaleraCluster] = models.GaleraCluster.objects.all()
    table = tables.GaleraClusterTable
    filterset = filtersets.GaleraClusterFilterSet
    filterset_form = forms.GaleraClusterFilterForm


class GaleraClusterEditView(generic.ObjectEditView):
    queryset: QuerySet[models.GaleraCluster] = models.GaleraCluster.objects.all()
    form = forms.GaleraClusterForm


class GaleraClusterDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.GaleraCluster] = models.GaleraCluster.objects.all()


class GaleraClusterBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.GaleraCluster] = models.GaleraCluster.objects.all()
    table = tables.GaleraClusterTable


class GaleraNodeView(GenericDetailView):
    queryset: QuerySet[models.GaleraNode] = models.GaleraNode.objects.all()


class GaleraNodeListView(generic.ObjectListView):
    queryset: QuerySet[models.GaleraNode] = models.GaleraNode.objects.all()
    table = tables.GaleraNodeTable
    filterset = filtersets.GaleraNodeFilterSet
    filterset_form = forms.GaleraNodeFilterForm


class GaleraNodeEditView(generic.ObjectEditView):
    queryset: QuerySet[models.GaleraNode] = models.GaleraNode.objects.all()
    form = forms.GaleraNodeForm


class GaleraNodeDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.GaleraNode] = models.GaleraNode.objects.all()


class GaleraNodeBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.GaleraNode] = models.GaleraNode.objects.all()
    table = tables.GaleraNodeTable


class WsrepTuningView(GenericDetailView):
    queryset: QuerySet[models.WsrepTuning] = models.WsrepTuning.objects.all()


class WsrepTuningListView(generic.ObjectListView):
    queryset: QuerySet[models.WsrepTuning] = models.WsrepTuning.objects.all()
    table = tables.WsrepTuningTable
    filterset = filtersets.WsrepTuningFilterSet
    filterset_form = forms.WsrepTuningFilterForm


class WsrepTuningEditView(generic.ObjectEditView):
    queryset: QuerySet[models.WsrepTuning] = models.WsrepTuning.objects.all()
    form = forms.WsrepTuningForm


class WsrepTuningDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.WsrepTuning] = models.WsrepTuning.objects.all()


class WsrepTuningBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.WsrepTuning] = models.WsrepTuning.objects.all()
    table = tables.WsrepTuningTable


class PostgresClusterView(GenericDetailView):
    queryset: QuerySet[models.PostgresCluster] = models.PostgresCluster.objects.all()


class PostgresClusterListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresCluster] = models.PostgresCluster.objects.all()
    table = tables.PostgresClusterTable
    filterset = filtersets.PostgresClusterFilterSet
    filterset_form = forms.PostgresClusterFilterForm


class PostgresClusterEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresCluster] = models.PostgresCluster.objects.all()
    form = forms.PostgresClusterForm


class PostgresClusterDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresCluster] = models.PostgresCluster.objects.all()


class PostgresClusterBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresCluster] = models.PostgresCluster.objects.all()
    table = tables.PostgresClusterTable


class PostgresClusterNodeView(GenericDetailView):
    queryset: QuerySet[models.PostgresClusterNode] = models.PostgresClusterNode.objects.all()


class PostgresClusterNodeListView(generic.ObjectListView):
    queryset: QuerySet[models.PostgresClusterNode] = models.PostgresClusterNode.objects.all()
    table = tables.PostgresClusterNodeTable
    filterset = filtersets.PostgresClusterNodeFilterSet
    filterset_form = forms.PostgresClusterNodeFilterForm


class PostgresClusterNodeEditView(generic.ObjectEditView):
    queryset: QuerySet[models.PostgresClusterNode] = models.PostgresClusterNode.objects.all()
    form = forms.PostgresClusterNodeForm


class PostgresClusterNodeDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.PostgresClusterNode] = models.PostgresClusterNode.objects.all()


class PostgresClusterNodeBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.PostgresClusterNode] = models.PostgresClusterNode.objects.all()
    table = tables.PostgresClusterNodeTable


class MariaDBReplicationView(GenericDetailView):
    queryset: QuerySet[models.MariaDBReplication] = models.MariaDBReplication.objects.all()


class MariaDBReplicationListView(generic.ObjectListView):
    queryset: QuerySet[models.MariaDBReplication] = models.MariaDBReplication.objects.all()
    table = tables.MariaDBReplicationTable
    filterset = filtersets.MariaDBReplicationFilterSet
    filterset_form = forms.MariaDBReplicationFilterForm


class MariaDBReplicationEditView(generic.ObjectEditView):
    queryset: QuerySet[models.MariaDBReplication] = models.MariaDBReplication.objects.all()
    form = forms.MariaDBReplicationForm


class MariaDBReplicationDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.MariaDBReplication] = models.MariaDBReplication.objects.all()


class MariaDBReplicationBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.MariaDBReplication] = models.MariaDBReplication.objects.all()
    table = tables.MariaDBReplicationTable


class MariaDBReplicationNodeView(GenericDetailView):
    queryset: QuerySet[models.MariaDBReplicationNode] = models.MariaDBReplicationNode.objects.all()


class MariaDBReplicationNodeListView(generic.ObjectListView):
    queryset: QuerySet[models.MariaDBReplicationNode] = models.MariaDBReplicationNode.objects.all()
    table = tables.MariaDBReplicationNodeTable
    filterset = filtersets.MariaDBReplicationNodeFilterSet
    filterset_form = forms.MariaDBReplicationNodeFilterForm


class MariaDBReplicationNodeEditView(generic.ObjectEditView):
    queryset: QuerySet[models.MariaDBReplicationNode] = models.MariaDBReplicationNode.objects.all()
    form = forms.MariaDBReplicationNodeForm


class MariaDBReplicationNodeDeleteView(generic.ObjectDeleteView):
    queryset: QuerySet[models.MariaDBReplicationNode] = models.MariaDBReplicationNode.objects.all()


class MariaDBReplicationNodeBulkDeleteView(generic.BulkDeleteView):
    queryset: QuerySet[models.MariaDBReplicationNode] = models.MariaDBReplicationNode.objects.all()
    table = tables.MariaDBReplicationNodeTable
