"""
Ip Sla REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: ipSla

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_current_sla_manager_rules: Get current IP SLA Manager Rules
    - add_post_sla_rules: Post IP SLA rules.
    - delete_sla_manager: Delete IP SLA Manager 
    - get_sla_manager_rule_info: Get IP SLA Manager Rule info
    - add_post_sla_rule: Post IP SLA rule.
    - get_sla_managers_state: Gets IP SLA Managers state details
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


def get_current_sla_manager_rules(
    appliance: dict,
) -> dict:
    """
    Get current IP SLA Manager Rules
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_current_sla_manager_rules(appliance)
    """
    logger.debug(f"get_current_sla_manager_rules(appliance={appliance})")
    
    url = RestURL.IPSLA_CONFIG_MANAGERS
    
    return applianceGetBySp(url, appliance)


def add_post_sla_rules(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Post IP SLA rules.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_sla_rules(appliance)
    """
    logger.debug(f"add_post_sla_rules(appliance={appliance})")
    
    url = RestURL.IPSLA_CONFIG_MANAGERS
    
    
    return appliancePostBySp(url, data, appliance)


def delete_sla_manager(
    appliance: dict,
    manager_name: str,
) -> dict:
    """
    Delete IP SLA Manager 
    
    Args:
        appliance: Appliance dict object with session
        manager_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_sla_manager(appliance, manager_name="value")
    """
    logger.debug(f"delete_sla_manager(appliance={appliance}, manager_name={manager_name})")
    
    url = RestURL.IPSLA_CONFIG_MANAGERS_MANAGER_NAME % (manager_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_sla_manager_rule_info(
    appliance: dict,
    manager_name: str,
) -> dict:
    """
    Get IP SLA Manager Rule info
    
    Args:
        appliance: Appliance dict object with session
        manager_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_sla_manager_rule_info(appliance, manager_name="value")
    """
    logger.debug(f"get_sla_manager_rule_info(appliance={appliance}, manager_name={manager_name})")
    
    url = RestURL.IPSLA_CONFIG_MANAGERS_MANAGER_NAME % (manager_name)
    
    return applianceGetBySp(url, appliance)


def add_post_sla_rule(
    appliance: dict,
    manager_name: str,
    down_action: Dict[str, Any],
    enable: bool,
    operation: Dict[str, Any],
    up_action: Dict[str, Any],
    comment: str = "",
    interval: int = 0,
    route_label_id: int = 0,
) -> dict:
    """
    Post IP SLA rule.
    
    Args:
        appliance: Appliance dict object with session
        manager_name: Path parameter
        down_action: No description
        enable: Flag to enable and disable manger rule
        operation: No description
        up_action: No description
        comment: Description about the rule
        interval: No description
        route_label_id: Route label ID
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_sla_rule(appliance, manager_name="value", down_action={...}, enable=True)
    """
    logger.debug(f"add_post_sla_rule(appliance={appliance}, manager_name={manager_name})")
    
    url = RestURL.IPSLA_CONFIG_MANAGERS_MANAGER_NAME % (manager_name)
    
    payload = {
        "downAction": down_action,
        "enable": enable,
        "operation": operation,
        "upAction": up_action,
        "comment": comment,
        "interval": interval,
        "routeLabelId": route_label_id,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_sla_managers_state(
    appliance: dict,
) -> dict:
    """
    Gets IP SLA Managers state details
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_sla_managers_state(appliance)
    """
    logger.debug(f"get_sla_managers_state(appliance={appliance})")
    
    url = RestURL.IPSLA_STATE_MANAGERS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_ipSla(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure ipSla with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_ipSla("<redacted-ip>", config)
    """
    logger.info(f"Configuring ipSla on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_ipSla is a template - customize for your use case")
    return {}

