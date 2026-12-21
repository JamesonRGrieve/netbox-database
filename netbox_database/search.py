# SPDX-License-Identifier: AGPL-3.0-or-later
"""Global search: NetBox's search box finds these records by name first, then by their other text."""

from __future__ import annotations

from netbox.search import SearchIndex

from .models import (
    Database,
    DatabaseServer,
    DatabaseUser,
    GaleraCluster,
    GaleraNode,
    MariaDBReplication,
    PostgresCluster,
    PostgresExtension,
    PostgresPublication,
    PostgresReplicationSlot,
    PostgresSubscription,
    PostgresTablespace,
    RedisAclUser,
)


class DatabaseIndex(SearchIndex):
    model = Database
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class DatabaseServerIndex(SearchIndex):
    model = DatabaseServer
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("listen_address", 150))
    display_attrs: tuple[str, ...] = ()


class DatabaseUserIndex(SearchIndex):
    model = DatabaseUser
    fields: tuple[tuple[str, int], ...] = (("username", 100),)
    display_attrs: tuple[str, ...] = ()


class GaleraClusterIndex(SearchIndex):
    model = GaleraCluster
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class GaleraNodeIndex(SearchIndex):
    model = GaleraNode
    fields: tuple[tuple[str, int], ...] = (("node_address", 150),)
    display_attrs: tuple[str, ...] = ()


class MariaDBReplicationIndex(SearchIndex):
    model = MariaDBReplication
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class PostgresClusterIndex(SearchIndex):
    model = PostgresCluster
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class PostgresExtensionIndex(SearchIndex):
    model = PostgresExtension
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class PostgresPublicationIndex(SearchIndex):
    model = PostgresPublication
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class PostgresReplicationSlotIndex(SearchIndex):
    model = PostgresReplicationSlot
    fields: tuple[tuple[str, int], ...] = (("name", 100),)
    display_attrs: tuple[str, ...] = ()


class PostgresSubscriptionIndex(SearchIndex):
    model = PostgresSubscription
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("slot_name", 150))
    display_attrs: tuple[str, ...] = ()


class PostgresTablespaceIndex(SearchIndex):
    model = PostgresTablespace
    fields: tuple[tuple[str, int], ...] = (("name", 100), ("location", 300))
    display_attrs: tuple[str, ...] = ()


class RedisAclUserIndex(SearchIndex):
    model = RedisAclUser
    fields: tuple[tuple[str, int], ...] = (("username", 100),)
    display_attrs: tuple[str, ...] = ()


indexes: tuple[type[SearchIndex], ...] = (
    DatabaseIndex,
    DatabaseServerIndex,
    DatabaseUserIndex,
    GaleraClusterIndex,
    GaleraNodeIndex,
    MariaDBReplicationIndex,
    PostgresClusterIndex,
    PostgresExtensionIndex,
    PostgresPublicationIndex,
    PostgresReplicationSlotIndex,
    PostgresSubscriptionIndex,
    PostgresTablespaceIndex,
    RedisAclUserIndex,
)
