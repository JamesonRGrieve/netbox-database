# SPDX-License-Identifier: AGPL-3.0-or-later
"""Model tests against a real DB (no mocks): creation, str, clean() rules, constraints, cascades.

Each 1:1-to-server row (MariaDBConfig / PostgresConfig / GaleraNode / PostgresClusterNode) needs a
fresh DatabaseServer per created object, so helpers mint distinct servers/devices."""

from typing import Any

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.utils import IntegrityError
from django.test import TestCase
from netbox_services.models import ServiceCatalog, ServiceInstance
from netbox_services.orm import manager
from utilities.testing import create_test_device, create_test_virtualmachine

from netbox_database.choices import (
    DatabaseEngineChoices,
    GaleraSSTMethodChoices,
    MariaDBReplicationRoleChoices,
    MariaDBReplicationSyncChoices,
    MariaDBReplicationTopologyChoices,
    PostgresHAModeChoices,
    PostgresRoleChoices,
    PostgresSlotTypeChoices,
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


def make_server(
    name: str, engine: str = DatabaseEngineChoices.MARIADB, version: str = "10.11", port: int = 3306
) -> DatabaseServer:
    return manager(DatabaseServer).create(
        name=name,
        engine=engine,
        version=version,
        port=port,
        device=create_test_device(f"host-{name}"),
    )


class DatabaseServerModelTest(TestCase):
    def test_create_str_url_and_engine_color(self) -> None:
        s = make_server("db1")
        self.assertEqual(str(s), "db1 (mariadb 10.11)")
        self.assertIn("/plugins/database/servers/", s.get_absolute_url())
        self.assertEqual(s.get_engine_color(), "blue")
        self.assertEqual(s.host, s.device)

    def test_name_unique(self) -> None:
        make_server("dup")
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(DatabaseServer).create(
                name="dup",
                engine=DatabaseEngineChoices.MYSQL,
                version="8.0",
                port=3306,
                device=create_test_device("host-dup2"),
            )

    def test_clean_requires_exactly_one_host_none(self) -> None:
        s = DatabaseServer(name="nohost", engine=DatabaseEngineChoices.MARIADB, version="10.11", port=3306)
        with self.assertRaises(ValidationError):
            s.clean()

    def test_clean_rejects_both_hosts(self) -> None:
        s = DatabaseServer(
            name="bothhost",
            engine=DatabaseEngineChoices.MARIADB,
            version="10.11",
            port=3306,
            device=create_test_device("host-both"),
            virtual_machine=create_test_virtualmachine("vm-both"),
        )
        with self.assertRaises(ValidationError):
            s.clean()

    def test_clean_accepts_vm_only(self) -> None:
        s = DatabaseServer(
            name="vmonly",
            engine=DatabaseEngineChoices.POSTGRESQL,
            version="16",
            port=5432,
            virtual_machine=create_test_virtualmachine("vm-only"),
        )
        s.clean()  # no raise
        s.save()
        self.assertEqual(s.host, s.virtual_machine)


class ConfigModelTest(TestCase):
    def test_mariadb_config_defaults_str_and_one_per_server(self) -> None:
        s = make_server("mdb")
        c = manager(MariaDBConfig).create(server=s)
        self.assertEqual(c.character_set_server, "utf8mb4")
        self.assertEqual(c.collation_server, "utf8mb4_unicode_ci")
        self.assertIsNone(c.innodb_doublewrite)  # NULL = engine default
        self.assertEqual(str(c), f"MariaDB config: {s}")
        self.assertIn("/plugins/database/mariadb-configs/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MariaDBConfig).create(server=s)

    def test_postgres_config_defaults_str_and_one_per_server(self) -> None:
        s = make_server("pg", engine=DatabaseEngineChoices.POSTGRESQL, version="16", port=5432)
        c = manager(PostgresConfig).create(server=s, wal_recycle=False, shared_buffers="512MB")
        self.assertEqual(c.password_encryption, "scram-sha-256")
        self.assertEqual(c.listen_addresses, "*")
        self.assertFalse(c.wal_recycle)
        self.assertIsNone(c.wal_init_zero)
        self.assertEqual(str(c), f"Postgres config: {s}")
        self.assertIn("/plugins/database/postgres-configs/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(PostgresConfig).create(server=s)


class NonSqlConfigModelTest(TestCase):
    def test_mongodb_config_defaults_str_clean_and_one_per_server(self) -> None:
        s = make_server("mongo", engine=DatabaseEngineChoices.MONGODB, version="7.0", port=27017)
        c = manager(MongoDBConfig).create(server=s)
        self.assertEqual(c.storage_engine, "wiredTiger")
        self.assertEqual(c.get_storage_engine_color(), "green")
        self.assertEqual(c.bind_ip, "0.0.0.0")
        self.assertTrue(c.auth_enabled)
        self.assertIsNone(c.cache_size_gb)  # NULL = engine default
        c.clean()  # no raise — mongodb engine
        self.assertEqual(str(c), f"MongoDB config: {s}")
        self.assertIn("/plugins/database/mongodb-configs/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MongoDBConfig).create(server=s)

    def test_mongodb_config_rejects_non_mongodb_server(self) -> None:
        s = make_server("mongo-bad")  # mariadb
        c = MongoDBConfig(server=s)
        with self.assertRaises(ValidationError):
            c.clean()

    def test_redis_config_defaults_str_clean_and_one_per_server(self) -> None:
        s = make_server("redis", engine=DatabaseEngineChoices.REDIS, version="7.2", port=6379)
        c = manager(RedisConfig).create(server=s)
        self.assertEqual(c.maxmemory_policy, "noeviction")
        self.assertEqual(c.get_maxmemory_policy_color(), "gray")
        self.assertEqual(c.databases, 16)
        self.assertFalse(c.appendonly)
        c.clean()  # no raise — redis engine
        self.assertEqual(str(c), f"Redis config: {s}")
        self.assertIn("/plugins/database/redis-configs/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(RedisConfig).create(server=s)

    def test_redis_config_accepts_valkey_server(self) -> None:
        s = make_server("valkey", engine=DatabaseEngineChoices.VALKEY, version="8.0", port=6379)
        c = RedisConfig(server=s, maxmemory="512mb")
        c.clean()  # no raise — valkey is redis-family

    def test_redis_config_rejects_non_redis_server(self) -> None:
        s = make_server("redis-bad", engine=DatabaseEngineChoices.POSTGRESQL, version="16", port=5432)
        c = RedisConfig(server=s)
        with self.assertRaises(ValidationError):
            c.clean()

    def test_mosquitto_config_defaults_str_clean_and_one_per_server(self) -> None:
        s = make_server("mqtt", engine=DatabaseEngineChoices.MOSQUITTO, version="2.0", port=1883)
        c = manager(MosquittoConfig).create(server=s)
        self.assertEqual(c.persistence, "file")
        self.assertEqual(c.get_persistence_color(), "green")
        self.assertEqual(c.max_connections, -1)
        self.assertFalse(c.allow_anonymous)
        self.assertFalse(c.tls_enabled)
        c.clean()  # no raise — mosquitto engine
        self.assertEqual(str(c), f"Mosquitto config: {s}")
        self.assertIn("/plugins/database/mosquitto-configs/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MosquittoConfig).create(server=s)

    def test_mosquitto_config_rejects_non_mosquitto_server(self) -> None:
        s = make_server("mqtt-bad")  # mariadb
        c = MosquittoConfig(server=s)
        with self.assertRaises(ValidationError):
            c.clean()


class DatabaseObjectsModelTest(TestCase):
    server: DatabaseServer

    @classmethod
    def setUpTestData(cls) -> None:
        cls.server = make_server("obj")

    def test_database_str_url_and_unique(self) -> None:
        d = manager(Database).create(server=self.server, name="app", owner="app")
        self.assertEqual(str(d), "obj: app")
        self.assertIn("/plugins/database/databases/", d.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(Database).create(server=self.server, name="app")

    def test_same_name_different_server_allowed(self) -> None:
        manager(Database).create(server=self.server, name="shared")
        other = make_server("obj2")
        manager(Database).create(server=other, name="shared")
        self.assertEqual(manager(Database).filter(name="shared").count(), 2)

    def test_user_str_url_and_unique(self) -> None:
        u = manager(DatabaseUser).create(server=self.server, username="app", credential_ref="db/app")
        self.assertEqual(str(u), "obj: app@%")
        self.assertEqual(u.credential_ref, "db/app")  # a path, not the secret
        self.assertIn("/plugins/database/users/", u.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(DatabaseUser).create(server=self.server, username="app", host_scope="%")

    def test_user_same_name_different_host_scope_allowed(self) -> None:
        manager(DatabaseUser).create(server=self.server, username="app2", host_scope="%")
        manager(DatabaseUser).create(server=self.server, username="app2", host_scope="10.0.0.0/8")
        self.assertEqual(manager(DatabaseUser).filter(username="app2").count(), 2)

    def test_grant_str_url_and_unique(self) -> None:
        u = manager(DatabaseUser).create(server=self.server, username="g")
        d = manager(Database).create(server=self.server, name="gdb")
        g = manager(DatabaseGrant).create(user=u, database=d, privileges="ALL")
        self.assertEqual(str(g), "g@gdb: ALL")
        self.assertIn("/plugins/database/grants/", g.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(DatabaseGrant).create(user=u, database=d, privileges="SELECT")

    def test_database_cascade_on_server_delete(self) -> None:
        manager(Database).create(server=self.server, name="cascade")
        manager(DatabaseUser).create(server=self.server, username="cascade")
        self.server.delete()
        self.assertEqual(manager(Database).count(), 0)
        self.assertEqual(manager(DatabaseUser).count(), 0)


class StructuredDatabaseObjectsModelTest(TestCase):
    pg: DatabaseServer
    db: Database

    @classmethod
    def setUpTestData(cls) -> None:
        cls.pg = make_server("pg-objects", DatabaseEngineChoices.POSTGRESQL, "16", 5432)
        cls.db = manager(Database).create(server=cls.pg, name="app")

    def test_postgres_objects_and_constraints(self) -> None:
        publication = manager(PostgresPublication).create(database=self.db, name="changes", tables=["public.orders"])
        subscription = manager(PostgresSubscription).create(
            database=self.db,
            name="upstream",
            connection_ref="database/postgres/publisher",
            publications=["changes"],
            slot_name="upstream",
        )
        tablespace = manager(PostgresTablespace).create(
            server=self.pg, name="fast", location="/srv/postgres/fast", owner="app"
        )
        extension = manager(PostgresExtension).create(
            database=self.db, name="pg_stat_statements", schema="public", version="1.10"
        )
        slot = manager(PostgresReplicationSlot).create(
            server=self.pg,
            name="debezium",
            slot_type=PostgresSlotTypeChoices.LOGICAL,
            plugin="pgoutput",
        )
        for obj, route in (
            (publication, "postgres-publications"),
            (subscription, "postgres-subscriptions"),
            (tablespace, "postgres-tablespaces"),
            (extension, "postgres-extensions"),
            (slot, "postgres-replication-slots"),
        ):
            obj.full_clean()
            self.assertIn(f"/plugins/database/{route}/", obj.get_absolute_url())
        self.assertEqual(slot.get_slot_type_color(), "purple")
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(PostgresExtension).create(database=self.db, name="pg_stat_statements")

    def test_postgres_objects_reject_other_engines_and_invalid_secret(self) -> None:
        maria = make_server("not-pg")
        maria_db = manager(Database).create(server=maria, name="app")
        with self.assertRaises(ValidationError):
            PostgresPublication(database=maria_db, name="bad").full_clean()
        with self.assertRaises(ValidationError):
            PostgresSubscription(
                database=self.db,
                name="bad-secret",
                connection_ref="postgres://inline",
            ).full_clean()
        with self.assertRaises(ValidationError):
            PostgresPublication(
                database=self.db,
                name="bad-tables",
                all_tables=True,
                tables=["public.orders"],
            ).full_clean()
        with self.assertRaises(ValidationError):
            PostgresReplicationSlot(
                server=self.pg,
                name="physical",
                slot_type=PostgresSlotTypeChoices.PHYSICAL,
                plugin="pgoutput",
            ).full_clean()

    def test_redis_acl_user(self) -> None:
        valkey = make_server("acl", DatabaseEngineChoices.VALKEY, "8.0", 6379)
        user = manager(RedisAclUser).create(
            server=valkey,
            username="app",
            credential_ref="database/valkey/app",
            key_patterns=["app:*"],
            channel_patterns=["events.*"],
            commands=["+@read", "+set"],
        )
        user.full_clean()
        self.assertEqual(str(user), "acl: app")
        self.assertIn("/plugins/database/redis-acl-users/", user.get_absolute_url())
        with self.assertRaises(ValidationError):
            RedisAclUser(server=valkey, username="inline", credential_ref="plaintext").full_clean()
        with self.assertRaises(ValidationError):
            RedisAclUser(server=self.pg, username="wrong-engine").full_clean()


class GaleraModelTest(TestCase):
    def test_cluster_defaults_str_color_and_unique(self) -> None:
        c = manager(GaleraCluster).create(name="galera-a")
        self.assertEqual(c.sst_method, GaleraSSTMethodChoices.MARIABACKUP)
        self.assertEqual(str(c), "galera-a")
        self.assertEqual(c.get_sst_method_color(), "green")
        self.assertIn("/plugins/database/galera-clusters/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(GaleraCluster).create(name="galera-a")

    def test_node_on_mysql_family_str_and_url(self) -> None:
        c = manager(GaleraCluster).create(name="galera-b")
        s = make_server("gnode", engine=DatabaseEngineChoices.MYSQL, version="8.0")
        n = manager(GaleraNode).create(cluster=c, server=s, node_address="10.0.0.1", is_bootstrap=True)
        n.clean()  # no raise — mysql family
        self.assertEqual(str(n), "galera-b: gnode")
        self.assertIn("/plugins/database/galera-nodes/", n.get_absolute_url())

    def test_node_rejects_postgres_server(self) -> None:
        c = manager(GaleraCluster).create(name="galera-c")
        s = make_server("gpg", engine=DatabaseEngineChoices.POSTGRESQL, version="16", port=5432)
        n = GaleraNode(cluster=c, server=s, node_address="10.0.0.2")
        with self.assertRaises(ValidationError):
            n.clean()

    def test_node_one_per_server(self) -> None:
        c = manager(GaleraCluster).create(name="galera-d")
        s = make_server("gone")
        manager(GaleraNode).create(cluster=c, server=s, node_address="10.0.0.3")
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(GaleraNode).create(cluster=c, server=s, node_address="10.0.0.4")

    def test_wsrep_tuning_is_typed_and_one_per_node(self) -> None:
        cluster = manager(GaleraCluster).create(name="galera-tuning")
        server = make_server("gtune")
        node = manager(GaleraNode).create(cluster=cluster, server=server, node_address="10.0.0.5")
        tuning = manager(WsrepTuning).create(
            node=node,
            slave_threads=8,
            fc_limit=32,
            fc_factor="0.5000",
            gcache_size="2G",
            gcache_recover=True,
            evs_suspect_timeout="PT5S",
        )
        self.assertEqual(str(tuning), f"wsrep tuning: {node}")
        self.assertIn("/plugins/database/wsrep-tunings/", tuning.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(WsrepTuning).create(node=node, slave_threads=4)


class PostgresClusterModelTest(TestCase):
    def test_cluster_defaults_str_color_and_unique(self) -> None:
        c = manager(PostgresCluster).create(name="pg-a", ha_mode=PostgresHAModeChoices.PATRONI)
        self.assertFalse(c.synchronous)
        self.assertEqual(str(c), "pg-a")
        self.assertEqual(c.get_ha_mode_color(), "green")
        self.assertIn("/plugins/database/postgres-clusters/", c.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(PostgresCluster).create(name="pg-a", ha_mode=PostgresHAModeChoices.REPMGR)

    def test_node_on_postgres_str_color_and_url(self) -> None:
        c = manager(PostgresCluster).create(name="pg-b", ha_mode=PostgresHAModeChoices.STREAMING)
        s = make_server("pgnode", engine=DatabaseEngineChoices.POSTGRESQL, version="16", port=5432)
        n = manager(PostgresClusterNode).create(cluster=c, server=s, role=PostgresRoleChoices.PRIMARY)
        n.clean()  # no raise
        self.assertEqual(str(n), "pg-b: pgnode (primary)")
        self.assertEqual(n.get_role_color(), "green")
        self.assertIn("/plugins/database/postgres-cluster-nodes/", n.get_absolute_url())

    def test_node_rejects_mariadb_server(self) -> None:
        c = manager(PostgresCluster).create(name="pg-c", ha_mode=PostgresHAModeChoices.PATRONI)
        s = make_server("pgm")  # mariadb
        n = PostgresClusterNode(cluster=c, server=s, role=PostgresRoleChoices.REPLICA)
        with self.assertRaises(ValidationError):
            n.clean()


class MariaDBReplicationModelTest(TestCase):
    def test_group_defaults_str_colors_and_unique(self) -> None:
        r = manager(MariaDBReplication).create(name="repl-a", topology=MariaDBReplicationTopologyChoices.MASTER_MASTER)
        self.assertEqual(r.sync_mode, MariaDBReplicationSyncChoices.ASYNC)
        self.assertTrue(r.gtid)
        self.assertFalse(r.ssl)
        self.assertFalse(r.seeded)
        self.assertTrue(r.fleet_managed)
        self.assertEqual(r.pair_label, "")
        self.assertIsNone(r.bind_address)
        self.assertIsNone(r.binlog_expire_days)
        self.assertEqual(str(r), "repl-a")
        self.assertEqual(r.get_topology_color(), "green")
        self.assertEqual(r.get_sync_mode_color(), "gray")
        self.assertIn("/plugins/database/mariadb-replications/", r.get_absolute_url())
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MariaDBReplication).create(name="repl-a", topology=MariaDBReplicationTopologyChoices.MASTER_SLAVE)

    def test_node_on_mysql_family_str_color_and_url(self) -> None:
        r = manager(MariaDBReplication).create(name="repl-b", topology=MariaDBReplicationTopologyChoices.MASTER_MASTER)
        s = make_server("rnode", engine=DatabaseEngineChoices.MYSQL, version="8.0")
        n = manager(MariaDBReplicationNode).create(
            replication=r,
            server=s,
            mariadb_server_id=1,
            role=MariaDBReplicationRoleChoices.CO_PRIMARY,
        )
        n.clean()  # no raise — mysql family
        self.assertEqual(str(n), "repl-b: rnode (co-primary)")
        self.assertEqual(n.get_role_color(), "purple")
        self.assertFalse(n.read_only)
        self.assertIn("/plugins/database/mariadb-replication-nodes/", n.get_absolute_url())

    def test_node_rejects_postgres_server(self) -> None:
        r = manager(MariaDBReplication).create(name="repl-c", topology=MariaDBReplicationTopologyChoices.MASTER_SLAVE)
        s = make_server("rpg", engine=DatabaseEngineChoices.POSTGRESQL, version="16", port=5432)
        n = MariaDBReplicationNode(
            replication=r, server=s, mariadb_server_id=2, role=MariaDBReplicationRoleChoices.REPLICA
        )
        with self.assertRaises(ValidationError):
            n.clean()

    def test_node_one_per_server(self) -> None:
        r = manager(MariaDBReplication).create(name="repl-d", topology=MariaDBReplicationTopologyChoices.MASTER_MASTER)
        s = make_server("rone")
        manager(MariaDBReplicationNode).create(
            replication=r,
            server=s,
            mariadb_server_id=1,
            role=MariaDBReplicationRoleChoices.CO_PRIMARY,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MariaDBReplicationNode).create(
                replication=r,
                server=s,
                mariadb_server_id=2,
                role=MariaDBReplicationRoleChoices.REPLICA,
            )

    def test_server_id_unique_within_group(self) -> None:
        r = manager(MariaDBReplication).create(name="repl-e", topology=MariaDBReplicationTopologyChoices.MASTER_MASTER)
        s1, s2 = make_server("re1"), make_server("re2")
        manager(MariaDBReplicationNode).create(
            replication=r,
            server=s1,
            mariadb_server_id=1,
            role=MariaDBReplicationRoleChoices.CO_PRIMARY,
        )
        with self.assertRaises(IntegrityError), transaction.atomic():
            manager(MariaDBReplicationNode).create(
                replication=r,
                server=s2,
                mariadb_server_id=1,
                role=MariaDBReplicationRoleChoices.CO_PRIMARY,
            )


class ServiceHostTest(TestCase):
    """Design rule 7 (N3): a DatabaseServer with a service instance runs on that instance's parent."""

    @staticmethod
    def base() -> dict[str, object]:
        return {"name": "n3db", "engine": DatabaseEngineChoices.MARIADB, "version": "10.11", "port": 3306}

    def test_host_must_be_the_instance_parent(self) -> None:
        vm: Any = create_test_virtualmachine("svc-host")
        other: Any = create_test_virtualmachine("svc-other")
        catalog = manager(ServiceCatalog).create(
            name="n3svc", display_name="N3", default_port=80, playbook="baremetal/install_n3svc.yml"
        )
        instance = manager(ServiceInstance).create(catalog=catalog, parent=vm, hostname="svc-host")
        DatabaseServer(**{**self.base(), "virtual_machine": vm, "service_instance": instance}).clean()
        with self.assertRaises(ValidationError):
            DatabaseServer(**{**self.base(), "virtual_machine": other, "service_instance": instance}).clean()
