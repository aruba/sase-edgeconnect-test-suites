"""
Event Management REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: eventManagement

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_appliance_notifies_orchestrator_when_change: Appliance notifies Orchestrator when a configuration change is made. If for some reason the change events didn't reach Orchestrator, Orchestrator can call this api to get any configuration events that it missed
    - get_current_event_notification_state: get the current event notification state
    - add_turn_off_event_notification_orchestrator: turn on/off event notification to Orchestrator
    - get_last_and_state_events_sent: The last configuration and state events sent by appliance to Orchestrator
    - list_resources_whose_changes_will: List of resources whose changes will be notified to Orchestrator
    - get_appliance_notifies_orchestrator_when_state: Appliance notifies Orchestrator when a state change happens on appliance. If for some reason the change events didn't reach Orchestrator, Orchestrator can call this api to get any state events that it missed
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


def get_appliance_notifies_orchestrator_when_change(
    appliance: dict,
) -> dict:
    """
    Appliance notifies Orchestrator when a configuration change is made. If for some reason the change events didn't reach Orchestrator, Orchestrator can call this api to get any configuration events that it missed
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_notifies_orchestrator_when_change(appliance)
    """
    logger.debug(f"get_appliance_notifies_orchestrator_when_change(appliance={appliance})")
    
    url = RestURL.CONFIG_EVENTS
    
    return applianceGetBySp(url, appliance)


def get_current_event_notification_state(
    appliance: dict,
) -> dict:
    """
    get the current event notification state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_event_notification_state(appliance)
    """
    logger.debug(f"get_current_event_notification_state(appliance={appliance})")
    
    url = RestURL.EVENT_NOTIFY
    
    return applianceGetBySp(url, appliance)


def add_turn_off_event_notification_orchestrator(
    appliance: dict,
    notify: bool,
) -> dict:
    """
    turn on/off event notification to Orchestrator
    
    Args:
        appliance: Appliance dict object with session
        notify: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_turn_off_event_notification_orchestrator(appliance, notify=True)
    """
    logger.debug(f"add_turn_off_event_notification_orchestrator(appliance={appliance})")
    
    url = RestURL.EVENT_NOTIFY
    
    payload = {
        "notify": notify,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_last_and_state_events_sent(
    appliance: dict,
) -> dict:
    """
    The last configuration and state events sent by appliance to Orchestrator
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_last_and_state_events_sent(appliance)
    """
    logger.debug(f"get_last_and_state_events_sent(appliance={appliance})")
    
    url = RestURL.LAST_EVENT
    
    return applianceGetBySp(url, appliance)


def list_resources_whose_changes_will(
    appliance: dict,
) -> dict:
    """
    List of resources whose changes will be notified to Orchestrator
    
    
    Returns:
        dict: API response
    
    Example:
        >>> list_resources_whose_changes_will(appliance)
    """
    logger.debug(f"list_resources_whose_changes_will(appliance={appliance})")
    
    url = RestURL.REGISTERED_EVENTS
    
    return applianceGetBySp(url, appliance)


def get_appliance_notifies_orchestrator_when_state(
    appliance: dict,
) -> dict:
    """
    Appliance notifies Orchestrator when a state change happens on appliance. If for some reason the change events didn't reach Orchestrator, Orchestrator can call this api to get any state events that it missed
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_appliance_notifies_orchestrator_when_state(appliance)
    """
    logger.debug(f"get_appliance_notifies_orchestrator_when_state(appliance={appliance})")
    
    url = RestURL.STATE_EVENTS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_eventManagement(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure eventManagement with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_eventManagement("<redacted-ip>", config)
    """
    logger.info(f"Configuring eventManagement on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_eventManagement is a template - customize for your use case")
    return {}

