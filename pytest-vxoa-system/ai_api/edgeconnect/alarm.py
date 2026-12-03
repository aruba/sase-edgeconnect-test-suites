"""
Alarm REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: alarm

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_active_alarms_orchestrator_which: Returns all active alarms to orchestrator which includes aggregated alarms and independent alarms when aggregation is enabled else all alarms will be sent.
    - get_returns_active_alarms_appliance_web: Returns all active alarms to appliance web-ui which includes aggregated alarms, sub-alarms and independent alarms.
    - get_returns_active_sub_alarms_appliance: Returns all active sub-alarms to appliance web-ui which includes aggregated alarms, sub-alarms and independent alarms.
    - add_acknowledges_alarms_whose_sequence_ids: Acknowledges alarms whose sequence IDs are provided
    - clear_alarms_whose_sequence_ids: Clears alarms whose sequence IDs are provided
    - delete_closed_alarms_whose_sequence: Delete closed alarms whose sequence IDs are provided
    - get_orchestrator_alarm_descriptions: Get Orchestrator alarm descriptions
    - add_notes_captured_alarms_whose_sequence: Notes captured for alarms whose sequence IDs are provided
    - get_returns_alarm_aggregation: Returns alarm aggregation settings
    - set_alarm_aggregation: Set alarm aggregation settings
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.appliancerestsession import (
    RestURL,
    applianceGetBySp,
    appliancePostBySp,
    applianceRestDeleteBySp
)


logger = logging.getLogger(__name__)


def get_returns_active_alarms_orchestrator_which(
    appliance: dict,
) -> dict:
    """
    Returns all active alarms to orchestrator which includes aggregated alarms and independent alarms when aggregation is enabled else all alarms will be sent.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_active_alarms_orchestrator_which(appliance)
    """
    logger.debug(f"get_returns_active_alarms_orchestrator_which(appliance={appliance})")
    
    url = RestURL.ALARM
    
    return applianceGetBySp(url, appliance)


def get_returns_active_alarms_appliance_web(
    appliance: dict,
) -> dict:
    """
    Returns all active alarms to appliance web-ui which includes aggregated alarms, sub-alarms and independent alarms.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_active_alarms_appliance_web(appliance)
    """
    logger.debug(f"get_returns_active_alarms_appliance_web(appliance={appliance})")
    
    url = RestURL.ALARM_ALL_ECOS_ALARMS
    
    return applianceGetBySp(url, appliance)


def get_returns_active_sub_alarms_appliance(
    appliance: dict,
) -> dict:
    """
    Returns all active sub-alarms to appliance web-ui which includes aggregated alarms, sub-alarms and independent alarms.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_active_sub_alarms_appliance(appliance)
    """
    logger.debug(f"get_returns_active_sub_alarms_appliance(appliance={appliance})")
    
    url = RestURL.ALARM_SUB_ALARMS
    
    return applianceGetBySp(url, appliance)


def add_acknowledges_alarms_whose_sequence_ids(
    appliance: dict,
    acked_by: str,
    acknowledge: bool,
    sequence_ids: List[int],
) -> dict:
    """
    Acknowledges alarms whose sequence IDs are provided
    
    Args:
        appliance: Appliance dict object with session
        acked_by: acked by user
        acknowledge: Ack (true), Un-Ack(false)
        sequence_ids: Alarm sequence IDs
    
    Returns:
        dict: API response
    
    Example:
        >>> add_acknowledges_alarms_whose_sequence_ids(appliance, acked_by="example", acknowledge=True)
    """
    logger.debug(f"add_acknowledges_alarms_whose_sequence_ids(appliance={appliance})")
    
    url = RestURL.ALARM_ACKNOWLEDGEMENT
    
    payload = {
        "ackedBy": acked_by,
        "acknowledge": acknowledge,
        "sequenceIds": sequence_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


def clear_alarms_whose_sequence_ids(
    appliance: dict,
    cleared_by: str,
    sequence_ids: List[int],
) -> dict:
    """
    Clears alarms whose sequence IDs are provided
    
    Args:
        appliance: Appliance dict object with session
        cleared_by: cleared by user
        sequence_ids: Alarm sequence IDs
    
    Returns:
        dict: API response
    
    Example:
        >>> clear_alarms_whose_sequence_ids(appliance, cleared_by="example", sequence_ids={...})
    """
    logger.debug(f"clear_alarms_whose_sequence_ids(appliance={appliance})")
    
    url = RestURL.ALARM_CLEARANCE
    
    payload = {
        "clearedBy": cleared_by,
        "sequenceIds": sequence_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_closed_alarms_whose_sequence(
    appliance: dict,
    sequence_ids: List[int],
) -> dict:
    """
    Delete closed alarms whose sequence IDs are provided
    
    Args:
        appliance: Appliance dict object with session
        sequence_ids: Closed Alarm sequence IDs
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_closed_alarms_whose_sequence(appliance, sequence_ids={...})
    """
    logger.debug(f"delete_closed_alarms_whose_sequence(appliance={appliance})")
    
    url = RestURL.ALARM_DELETE
    
    payload = {
        "sequenceIds": sequence_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_orchestrator_alarm_descriptions(
    appliance: dict,
) -> dict:
    """
    Get Orchestrator alarm descriptions
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_orchestrator_alarm_descriptions(appliance)
    """
    logger.debug(f"get_orchestrator_alarm_descriptions(appliance={appliance})")
    
    url = RestURL.ALARM_DESC
    
    return applianceGetBySp(url, appliance)


def add_notes_captured_alarms_whose_sequence(
    appliance: dict,
    note: str,
    sequence_ids: List[int],
) -> dict:
    """
    Notes captured for alarms whose sequence IDs are provided
    
    Args:
        appliance: Appliance dict object with session
        note: Alarm Notes
        sequence_ids: Alarm sequence IDs
    
    Returns:
        dict: API response
    
    Example:
        >>> add_notes_captured_alarms_whose_sequence(appliance, note="example", sequence_ids={...})
    """
    logger.debug(f"add_notes_captured_alarms_whose_sequence(appliance={appliance})")
    
    url = RestURL.ALARM_NOTE
    
    payload = {
        "note": note,
        "sequenceIds": sequence_ids,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_alarm_aggregation(
    appliance: dict,
) -> dict:
    """
    Returns alarm aggregation settings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_alarm_aggregation(appliance)
    """
    logger.debug(f"get_returns_alarm_aggregation(appliance={appliance})")
    
    url = RestURL.ALARM_AGGREGATION_SETTINGS
    
    return applianceGetBySp(url, appliance)


def set_alarm_aggregation(
    appliance: dict,
    aggregation_enabled: bool,
) -> dict:
    """
    Set alarm aggregation settings
    
    Args:
        appliance: Appliance dict object with session
        aggregation_enabled: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> set_alarm_aggregation(appliance, aggregation_enabled=True)
    """
    logger.debug(f"set_alarm_aggregation(appliance={appliance})")
    
    url = RestURL.ALARM_AGGREGATION_SETTINGS
    
    payload = {
        "aggregationEnabled": aggregation_enabled,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_alarm(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure alarm with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_alarm("<redacted-ip>", config)
    """
    logger.info(f"Configuring alarm on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_alarm is a template - customize for your use case")
    return {}

