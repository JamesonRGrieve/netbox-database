# SPDX-License-Identifier: AGPL-3.0-or-later
"""FilterSet tests against a real DB (no mocks): FK-id scoping, choice filters, and search()."""

from django.db.models import QuerySet
from django.test import TestCase
from utilities.testing import create_test_device

from netbox_database.choices import (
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
from netbox_database.filtersets import (
    DatabaseFilterSet,
    DatabaseGrantFilterSet,
    DatabaseServerFilterSet,
    DatabaseUserFilterSet,
    GaleraClusterFilterSet,
    GaleraNodeFilterSet,
    MariaDBConfigFilterSet,
    MariaDBReplicationFilterSet,
    MariaDBReplicationNodeFilterSet,
    MongoDBConfigFilterSet,
    MosquittoConfigFilterSet,
    PostgresClusterFilterSet,
    PostgresClusterNodeFilterSet,
    PostgresConfigFilterSet,
    PostgresExtensionFilterSet,
    PostgresPublicationFilterSet,
    PostgresReplicationSlotFilterSet,
    PostgresSubscriptionFilterSet,
    PostgresTablespaceFilterSet,
    RedisAclUserFilterSet,
    RedisConfigFilterSet,
    WsrepTuningFilterSet,
)
from netbox_database.models import (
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


def _server(
    name: str, engine: str = DatabaseEngineChoices.MARIADB, version: str = "10.11", port: int = 3306
) -> DatabaseServer:
    return DatabaseServer.objects.create(
        name=name, engine=engine, version=version, port=port, device=create_test_device(f"h-{name}")
    )


class DatabaseServerFilterSetTest(TestCase):
    s1: DatabaseServer
    s2: DatabaseServer

    queryset: QuerySet[DatabaseServer] = DatabaseServer.objects.all()

    @classmethod
    def setUpTestData(cls) -> None:
        cls.s1 = _server("mdb1", DatabaseEngineChoices.MARIADB)
        cls.s2 = _server("pg1", DatabaseEngineChoices.POSTGRESQL, "16", 5432)

    def test_engine(self) -> None:
        self.assertEqual(DatabaseServerFilterSet({"engine": ["postgresql"]}, self.queryset).qs.count(), 1)

    def test_device_id_scopes(self) -> None:
        self.assertEqual(DatabaseServerFilterSet({"device_id": [self.s1.device_id]}, self.queryset).qs.count(), 1)

    def test_search(self) -> None:
        self.assertEqual(DatabaseServerFilterSet({"q": "pg1"}, self.queryset).qs.count(), 1)


class DatabaseObjectsFilterSetTest(TestCase):
    s1: DatabaseServer
    s2: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.s1 = _server("f1")
        cls.s2 = _server("f2")
        Database.objects.bulk_create(
            [
                Database(server=cls.s1, name="alpha", owner="a"),
                Database(server=cls.s1, name="beta", owner="b"),
                Database(server=cls.s2, name="gamma", owner="c"),
            ]
        )
        DatabaseUser.objects.bulk_create(
            [
                DatabaseUser(server=cls.s1, username="ada"),
                DatabaseUser(server=cls.s1, username="bob"),
                DatabaseUser(server=cls.s2, username="cy"),
            ]
        )

    def test_database_server_scope(self) -> None:
        self.assertEqual(DatabaseFilterSet({"server_id": [self.s1.pk]}, Database.objects.all()).qs.count(), 2)

    def test_database_search(self) -> None:
        self.assertEqual(DatabaseFilterSet({"q": "gamma"}, Database.objects.all()).qs.count(), 1)

    def test_user_server_scope(self) -> None:
        self.assertEqual(
            DatabaseUserFilterSet({"server_id": [self.s1.pk]}, DatabaseUser.objects.all()).qs.count(),
            2,
        )

    def test_user_search(self) -> None:
        self.assertEqual(DatabaseUserFilterSet({"q": "cy"}, DatabaseUser.objects.all()).qs.count(), 1)

    def test_grant_user_and_database_scope(self) -> None:
        u = DatabaseUser.objects.get(username="ada")
        d = Database.objects.get(name="alpha")
        DatabaseGrant.objects.create(user=u, database=d, privileges="ALL")
        qs = DatabaseGrant.objects.all()
        self.assertEqual(DatabaseGrantFilterSet({"user_id": [u.pk]}, qs).qs.count(), 1)
        self.assertEqual(DatabaseGrantFilterSet({"database_id": [d.pk]}, qs).qs.count(), 1)
        self.assertEqual(DatabaseGrantFilterSet({"q": "ALL"}, qs).qs.count(), 1)


class NonSqlConfigFilterSetTest(TestCase):
    mo1: DatabaseServer
    mo2: DatabaseServer
    re1: DatabaseServer
    re2: DatabaseServer
    mq1: DatabaseServer
    mq2: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.mo1 = _server("mo1", DatabaseEngineChoices.MONGODB, "7.0", 27017)
        cls.mo2 = _server("mo2", DatabaseEngineChoices.MONGODB, "7.0", 27017)
        MongoDBConfig.objects.bulk_create(
            [
                MongoDBConfig(
                    server=cls.mo1,
                    storage_engine=MongoStorageEngineChoices.WIREDTIGER,
                    repl_set_name="rs0",
                ),
                MongoDBConfig(server=cls.mo2, storage_engine=MongoStorageEngineChoices.INMEMORY),
            ]
        )
        cls.re1 = _server("re1", DatabaseEngineChoices.REDIS, "7.2", 6379)
        cls.re2 = _server("re2", DatabaseEngineChoices.VALKEY, "8.0", 6379)
        RedisConfig.objects.bulk_create(
            [
                RedisConfig(
                    server=cls.re1,
                    maxmemory="512mb",
                    maxmemory_policy=RedisMaxmemoryPolicyChoices.ALLKEYS_LRU,
                ),
                RedisConfig(server=cls.re2, maxmemory_policy=RedisMaxmemoryPolicyChoices.NOEVICTION),
            ]
        )
        cls.mq1 = _server("mq1", DatabaseEngineChoices.MOSQUITTO, "2.0", 1883)
        cls.mq2 = _server("mq2", DatabaseEngineChoices.MOSQUITTO, "2.0", 1883)
        MosquittoConfig.objects.bulk_create(
            [
                MosquittoConfig(server=cls.mq1, persistence=MosquittoPersistenceChoices.FILE, tls_enabled=True),
                MosquittoConfig(server=cls.mq2, persistence=MosquittoPersistenceChoices.MEMORY),
            ]
        )

    def test_mongodb_server_scope_engine_and_search(self) -> None:
        qs = MongoDBConfig.objects.all()
        self.assertEqual(MongoDBConfigFilterSet({"server_id": [self.mo1.pk]}, qs).qs.count(), 1)
        self.assertEqual(
            MongoDBConfigFilterSet({"storage_engine": [MongoStorageEngineChoices.INMEMORY]}, qs).qs.count(),
            1,
        )
        self.assertEqual(MongoDBConfigFilterSet({"q": "rs0"}, qs).qs.count(), 1)

    def test_redis_server_scope_policy_and_search(self) -> None:
        qs = RedisConfig.objects.all()
        self.assertEqual(RedisConfigFilterSet({"server_id": [self.re2.pk]}, qs).qs.count(), 1)
        self.assertEqual(
            RedisConfigFilterSet({"maxmemory_policy": [RedisMaxmemoryPolicyChoices.ALLKEYS_LRU]}, qs).qs.count(),
            1,
        )
        self.assertEqual(RedisConfigFilterSet({"q": "512mb"}, qs).qs.count(), 1)

    def test_mosquitto_server_scope_persistence_and_search(self) -> None:
        qs = MosquittoConfig.objects.all()
        self.assertEqual(MosquittoConfigFilterSet({"server_id": [self.mq1.pk]}, qs).qs.count(), 1)
        self.assertEqual(
            MosquittoConfigFilterSet({"persistence": [MosquittoPersistenceChoices.MEMORY]}, qs).qs.count(),
            1,
        )
        self.assertEqual(MosquittoConfigFilterSet({"q": "mq1"}, qs).qs.count(), 1)


class StructuredDatabaseObjectsFilterSetTest(TestCase):
    server: DatabaseServer
    db1: Database
    db2: Database
    valkey: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.server = _server("structured-pg", DatabaseEngineChoices.POSTGRESQL, "16", 5432)
        cls.db1 = Database.objects.create(server=cls.server, name="one")
        cls.db2 = Database.objects.create(server=cls.server, name="two")
        PostgresPublication.objects.create(database=cls.db1, name="orders", all_tables=True)
        PostgresPublication.objects.create(database=cls.db2, name="audit")
        PostgresSubscription.objects.create(
            database=cls.db1,
            name="upstream",
            connection_ref="postgres/upstream",
            enabled=True,
        )
        PostgresSubscription.objects.create(
            database=cls.db2,
            name="disabled",
            connection_ref="postgres/disabled",
            enabled=False,
        )
        PostgresTablespace.objects.create(server=cls.server, name="fast", location="/srv/fast")
        PostgresExtension.objects.create(database=cls.db1, name="postgis", version="3.5")
        PostgresReplicationSlot.objects.create(
            server=cls.server,
            name="cdc",
            slot_type=PostgresSlotTypeChoices.LOGICAL,
            plugin="pgoutput",
        )
        cls.valkey = _server("structured-valkey", DatabaseEngineChoices.VALKEY, "8.0", 6379)
        RedisAclUser.objects.create(server=cls.valkey, username="app", enabled=True)

    def test_postgres_database_scopes_and_search(self) -> None:
        self.assertEqual(
            PostgresPublicationFilterSet({"database_id": [self.db1.pk]}, PostgresPublication.objects.all()).qs.count(),
            1,
        )
        self.assertEqual(
            PostgresSubscriptionFilterSet({"enabled": False}, PostgresSubscription.objects.all()).qs.count(),
            1,
        )
        self.assertEqual(
            PostgresExtensionFilterSet({"q": "postgis"}, PostgresExtension.objects.all()).qs.count(),
            1,
        )

    def test_postgres_server_scopes_and_choices(self) -> None:
        self.assertEqual(
            PostgresTablespaceFilterSet({"server_id": [self.server.pk]}, PostgresTablespace.objects.all()).qs.count(),
            1,
        )
        self.assertEqual(
            PostgresReplicationSlotFilterSet(
                {"slot_type": [PostgresSlotTypeChoices.LOGICAL]},
                PostgresReplicationSlot.objects.all(),
            ).qs.count(),
            1,
        )

    def test_postgres_object_searches(self) -> None:
        self.assertEqual(PostgresPublicationFilterSet({"q": "orders"}, PostgresPublication.objects.all()).qs.count(), 1)
        self.assertEqual(PostgresPublicationFilterSet({"q": "one"}, PostgresPublication.objects.all()).qs.count(), 1)
        self.assertEqual(
            PostgresSubscriptionFilterSet({"q": "upstream"}, PostgresSubscription.objects.all()).qs.count(), 1
        )
        self.assertEqual(
            PostgresTablespaceFilterSet({"q": "/srv/fast"}, PostgresTablespace.objects.all()).qs.count(), 1
        )
        self.assertEqual(
            PostgresReplicationSlotFilterSet({"q": "pgoutput"}, PostgresReplicationSlot.objects.all()).qs.count(), 1
        )
        self.assertEqual(
            PostgresReplicationSlotFilterSet({"q": "nomatch"}, PostgresReplicationSlot.objects.all()).qs.count(), 0
        )

    def test_redis_acl_scope_and_search(self) -> None:
        qs = RedisAclUser.objects.all()
        self.assertEqual(RedisAclUserFilterSet({"server_id": [self.valkey.pk]}, qs).qs.count(), 1)
        self.assertEqual(RedisAclUserFilterSet({"q": "app"}, qs).qs.count(), 1)


class GaleraFilterSetTest(TestCase):
    c1: GaleraCluster
    c2: GaleraCluster
    s1: DatabaseServer
    s2: DatabaseServer
    tuning: WsrepTuning

    @classmethod
    def setUpTestData(cls) -> None:
        cls.c1 = GaleraCluster.objects.create(name="gcl-a", sst_method=GaleraSSTMethodChoices.MARIABACKUP)
        cls.c2 = GaleraCluster.objects.create(name="gcl-b", sst_method=GaleraSSTMethodChoices.RSYNC)
        cls.s1 = _server("gn1", DatabaseEngineChoices.MYSQL, "8.0")
        cls.s2 = _server("gn2", DatabaseEngineChoices.MARIADB)
        GaleraNode.objects.bulk_create(
            [
                GaleraNode(cluster=cls.c1, server=cls.s1, node_address="10.0.0.1"),
                GaleraNode(cluster=cls.c1, server=cls.s2, node_address="10.0.0.2"),
            ]
        )
        cls.tuning = WsrepTuning.objects.create(
            node=GaleraNode.objects.get(server=cls.s1),
            gcache_recover=True,
        )

    def test_cluster_sst_method(self) -> None:
        self.assertEqual(
            GaleraClusterFilterSet(
                {"sst_method": [GaleraSSTMethodChoices.RSYNC]}, GaleraCluster.objects.all()
            ).qs.count(),
            1,
        )

    def test_cluster_search(self) -> None:
        self.assertEqual(GaleraClusterFilterSet({"q": "gcl-b"}, GaleraCluster.objects.all()).qs.count(), 1)

    def test_node_cluster_scope_and_search(self) -> None:
        qs = GaleraNode.objects.all()
        self.assertEqual(GaleraNodeFilterSet({"cluster_id": [self.c1.pk]}, qs).qs.count(), 2)
        self.assertEqual(GaleraNodeFilterSet({"q": "10.0.0.1"}, qs).qs.count(), 1)

    def test_wsrep_tuning_node_scope_and_search(self) -> None:
        qs = WsrepTuning.objects.all()
        self.assertEqual(WsrepTuningFilterSet({"node_id": [self.tuning.node_id]}, qs).qs.count(), 1)
        self.assertEqual(WsrepTuningFilterSet({"q": "gn1"}, qs).qs.count(), 1)


class ServerConfigSearchFilterSetTest(TestCase):
    maria: DatabaseServer
    pg: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.maria = _server("cfg-maria", DatabaseEngineChoices.MARIADB)
        cls.pg = _server("cfg-pg", DatabaseEngineChoices.POSTGRESQL, "16", 5432)
        MariaDBConfig.objects.create(server=cls.maria)
        PostgresConfig.objects.create(server=cls.pg)

    def test_mariadb_config_search_matches_the_server_name(self) -> None:
        qs = MariaDBConfig.objects.all()
        self.assertEqual(MariaDBConfigFilterSet({"q": "cfg-maria"}, qs).qs.count(), 1)
        self.assertEqual(MariaDBConfigFilterSet({"q": "cfg-pg"}, qs).qs.count(), 0)

    def test_postgres_config_search_matches_the_server_name(self) -> None:
        qs = PostgresConfig.objects.all()
        self.assertEqual(PostgresConfigFilterSet({"q": "cfg-pg"}, qs).qs.count(), 1)
        self.assertEqual(PostgresConfigFilterSet({"q": "cfg-maria"}, qs).qs.count(), 0)


class PostgresClusterFilterSetTest(TestCase):
    c1: PostgresCluster
    c2: PostgresCluster
    s1: DatabaseServer
    s2: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.c1 = PostgresCluster.objects.create(name="pcl-a", ha_mode=PostgresHAModeChoices.PATRONI)
        cls.c2 = PostgresCluster.objects.create(name="pcl-b", ha_mode=PostgresHAModeChoices.STREAMING)
        cls.s1 = _server("pn1", DatabaseEngineChoices.POSTGRESQL, "16", 5432)
        cls.s2 = _server("pn2", DatabaseEngineChoices.POSTGRESQL, "16", 5432)
        PostgresClusterNode.objects.bulk_create(
            [
                PostgresClusterNode(cluster=cls.c1, server=cls.s1, role=PostgresRoleChoices.PRIMARY),
                PostgresClusterNode(cluster=cls.c1, server=cls.s2, role=PostgresRoleChoices.REPLICA),
            ]
        )

    def test_cluster_ha_mode(self) -> None:
        self.assertEqual(
            PostgresClusterFilterSet(
                {"ha_mode": [PostgresHAModeChoices.PATRONI]}, PostgresCluster.objects.all()
            ).qs.count(),
            1,
        )

    def test_cluster_search(self) -> None:
        self.assertEqual(PostgresClusterFilterSet({"q": "pcl-b"}, PostgresCluster.objects.all()).qs.count(), 1)

    def test_node_search_matches_cluster_and_server(self) -> None:
        qs = PostgresClusterNode.objects.all()
        self.assertEqual(PostgresClusterNodeFilterSet({"q": "pcl-a"}, qs).qs.count(), 2)
        self.assertEqual(PostgresClusterNodeFilterSet({"q": "pn1"}, qs).qs.count(), 1)

    def test_node_cluster_scope_and_role(self) -> None:
        qs = PostgresClusterNode.objects.all()
        self.assertEqual(PostgresClusterNodeFilterSet({"cluster_id": [self.c1.pk]}, qs).qs.count(), 2)
        self.assertEqual(PostgresClusterNodeFilterSet({"role": [PostgresRoleChoices.PRIMARY]}, qs).qs.count(), 1)


class MariaDBReplicationFilterSetTest(TestCase):
    r1: MariaDBReplication
    r2: MariaDBReplication
    s1: DatabaseServer
    s2: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.r1 = MariaDBReplication.objects.create(
            name="mrepl-a",
            topology=MariaDBReplicationTopologyChoices.MASTER_MASTER,
            sync_mode=MariaDBReplicationSyncChoices.SEMI_SYNC,
        )
        cls.r2 = MariaDBReplication.objects.create(
            name="mrepl-b",
            topology=MariaDBReplicationTopologyChoices.MASTER_SLAVE,
            seeded=True,
            fleet_managed=False,
        )
        cls.s1 = _server("mrn1", DatabaseEngineChoices.MARIADB)
        cls.s2 = _server("mrn2", DatabaseEngineChoices.MYSQL, "8.0")
        MariaDBReplicationNode.objects.bulk_create(
            [
                MariaDBReplicationNode(
                    replication=cls.r1,
                    server=cls.s1,
                    mariadb_server_id=1,
                    role=MariaDBReplicationRoleChoices.CO_PRIMARY,
                ),
                MariaDBReplicationNode(
                    replication=cls.r1,
                    server=cls.s2,
                    mariadb_server_id=2,
                    role=MariaDBReplicationRoleChoices.CO_PRIMARY,
                ),
            ]
        )

    def test_group_topology_and_sync(self) -> None:
        self.assertEqual(
            MariaDBReplicationFilterSet(
                {"topology": [MariaDBReplicationTopologyChoices.MASTER_MASTER]},
                MariaDBReplication.objects.all(),
            ).qs.count(),
            1,
        )
        self.assertEqual(
            MariaDBReplicationFilterSet(
                {"sync_mode": [MariaDBReplicationSyncChoices.SEMI_SYNC]},
                MariaDBReplication.objects.all(),
            ).qs.count(),
            1,
        )

    def test_group_search(self) -> None:
        self.assertEqual(
            MariaDBReplicationFilterSet({"q": "mrepl-b"}, MariaDBReplication.objects.all()).qs.count(),
            1,
        )

    def test_group_seeded_and_fleet_managed(self) -> None:
        qs = MariaDBReplication.objects.all()
        self.assertEqual(list(MariaDBReplicationFilterSet({"seeded": True}, qs).qs), [self.r2])
        self.assertEqual(list(MariaDBReplicationFilterSet({"seeded": False}, qs).qs), [self.r1])
        self.assertEqual(list(MariaDBReplicationFilterSet({"fleet_managed": True}, qs).qs), [self.r1])
        self.assertEqual(list(MariaDBReplicationFilterSet({"fleet_managed": False}, qs).qs), [self.r2])

    def test_group_pair_label_and_binlog_days(self) -> None:
        MariaDBReplication.objects.filter(pk=self.r2.pk).update(pair_label="wp-b", binlog_expire_days=21)
        qs = MariaDBReplication.objects.all()
        self.assertEqual(list(MariaDBReplicationFilterSet({"pair_label": ["wp-b"]}, qs).qs), [self.r2])
        self.assertEqual(list(MariaDBReplicationFilterSet({"binlog_expire_days": [21]}, qs).qs), [self.r2])

    def test_node_replication_scope_role_and_search(self) -> None:
        qs = MariaDBReplicationNode.objects.all()
        self.assertEqual(MariaDBReplicationNodeFilterSet({"replication_id": [self.r1.pk]}, qs).qs.count(), 2)
        self.assertEqual(
            MariaDBReplicationNodeFilterSet({"role": [MariaDBReplicationRoleChoices.CO_PRIMARY]}, qs).qs.count(),
            2,
        )
        self.assertEqual(MariaDBReplicationNodeFilterSet({"q": "mrn1"}, qs).qs.count(), 1)
