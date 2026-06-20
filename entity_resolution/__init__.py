"""Sigma Entity Resolution package exports."""

from entity_resolution.entity_buffer import BufferedEntity, EntityBuffer
from entity_resolution.entity_resolution_events import (
    ENTITY_NOT_FOUND,
    ENTITY_RESOLUTION_EVENTS,
    ENTITY_RESOLVE_REQUESTED,
    ENTITY_RESOLVED,
    create_entity_resolution_event,
)
from entity_resolution.entity_resolution_manager import EntityResolutionManager
from entity_resolution.entity_resolver import EntityResolutionResult, EntityResolver

__all__ = [
    "ENTITY_NOT_FOUND",
    "ENTITY_RESOLUTION_EVENTS",
    "ENTITY_RESOLVE_REQUESTED",
    "ENTITY_RESOLVED",
    "BufferedEntity",
    "EntityBuffer",
    "EntityResolutionManager",
    "EntityResolutionResult",
    "EntityResolver",
    "create_entity_resolution_event",
]
