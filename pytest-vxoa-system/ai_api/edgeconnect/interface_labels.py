"""
Interface Labels REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: interfaceLabels

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_returns_labels_both_types_interfaces: Returns all the labels for both types of interfaces, wan and lan
    - add_saves_both_wan_and_lan: Saves both Wan and Lan labels
    - get_returns_labels_given_type: Returns all the labels for the given type
    - delete_labelid_type: Delete the {labelId} in {type}
    - get_interface_labels_wan_type: Get Interface Labels Wan Type.
    - modify_interface_labels_wan_type: Modify Interface Labels Wan Type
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


def get_returns_labels_both_types_interfaces(
    appliance: dict,
) -> dict:
    """
    Returns all the labels for both types of interfaces, wan and lan
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_labels_both_types_interfaces(appliance)
    """
    logger.debug(f"get_returns_labels_both_types_interfaces(appliance={appliance})")
    
    url = RestURL.INTERFACES_LABELS
    
    return applianceGetBySp(url, appliance)


def add_saves_both_wan_and_lan(
    appliance: dict,
    lan: Optional[Dict[str, Any]] = None,
    wan: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Saves both Wan and Lan labels
    
    Args:
        appliance: Appliance dict object with session
        lan: No description
        wan: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_saves_both_wan_and_lan(appliance)
    """
    logger.debug(f"add_saves_both_wan_and_lan(appliance={appliance})")
    
    url = RestURL.INTERFACES_LABELS
    
    payload = {
        "lan": lan,
        "wan": wan,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_labels_given_type(
    appliance: dict,
    type: str,
) -> dict:
    """
    Returns all the labels for the given type
    
    Args:
        appliance: Appliance dict object with session
        type: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_labels_given_type(appliance, type="value")
    """
    logger.debug(f"get_returns_labels_given_type(appliance={appliance}, type={type})")
    
    url = RestURL.INTERFACE_LABELS_TYPE % (type)
    
    return applianceGetBySp(url, appliance)


def delete_labelid_type(
    appliance: dict,
    type: str,
    label_id: str,
) -> dict:
    """
    Delete the {labelId} in {type}
    
    Args:
        appliance: Appliance dict object with session
        type: Path parameter
        label_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_labelid_type(appliance, type="value", label_id="value")
    """
    logger.debug(f"delete_labelid_type(appliance={appliance}, type={type}, label_id={label_id})")
    
    url = RestURL.INTERFACE_LABELS_TYPE_LABEL_ID % (type, label_id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_interface_labels_wan_type(
    appliance: dict,
) -> dict:
    """
    Get Interface Labels Wan Type.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_interface_labels_wan_type(appliance)
    """
    logger.debug(f"get_interface_labels_wan_type(appliance={appliance})")
    
    url = RestURL.INTERFACE_LABELS_WAN_TYPE
    
    return applianceGetBySp(url, appliance)


def modify_interface_labels_wan_type(
    appliance: dict,
    wan: Dict[str, Any],
) -> dict:
    """
    Modify Interface Labels Wan Type
    
    Args:
        appliance: Appliance dict object with session
        wan: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_interface_labels_wan_type(appliance, wan={...})
    """
    logger.debug(f"modify_interface_labels_wan_type(appliance={appliance})")
    
    url = RestURL.INTERFACE_LABELS_WAN_TYPE
    
    payload = {
        "wan": wan,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_interfaceLabel(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure interfaceLabel with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_interfaceLabel("<redacted-ip>", config)
    """
    logger.info(f"Configuring interfaceLabel on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_interfaceLabel is a template - customize for your use case")
    return {}

