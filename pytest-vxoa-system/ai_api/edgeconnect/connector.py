"""
Connector REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: connector

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_loads_connector_stored_appliance: Loads connector details stored in appliance
    - add_install_pods_and_connector_appliance: Install pods and connector in appliance
    - delete_uninstall_connector_pods_appliance_and: Uninstall connector, pods from appliance and clears connector bindings
    - get_returns_connector_status: Returns connector status
    - get_returns_veth_interface_this_specifically: Returns veth interface details, this is specifically used for SSE Connector.
    - add_save_veth_interface_this_specifically: Save veth interface details, this is specifically used for SSE Connector.
    - remove_veth_interface_this_specifically: Removes veth interface details, this is specifically used for SSE Connector.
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


def get_loads_connector_stored_appliance(
    appliance: dict,
) -> dict:
    """
    Loads connector details stored in appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_loads_connector_stored_appliance(appliance)
    """
    logger.debug(f"get_loads_connector_stored_appliance(appliance={appliance})")
    
    url = RestURL.SSE_CONNECTOR
    
    return applianceGetBySp(url, appliance)


def add_install_pods_and_connector_appliance(
    appliance: dict,
    connector_name: str = "",
    zone_name: str = "",
    connector_token: str = "",
    options: Optional[List[str]] = None,
    opt_download: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Install pods and connector in appliance
    
    Args:
        appliance: Appliance dict object with session
        connector_name: connector name
        zone_name: zone name associated to the connector
        connector_token: token generated while creating connector in axis portal
        options: install options defines whether to download, install or both
        opt_download: defines where to collect the connector image - from orchestrator (or) from po...
    
    Returns:
        dict: API response
    
    Example:
        >>> add_install_pods_and_connector_appliance(appliance)
    """
    logger.debug(f"add_install_pods_and_connector_appliance(appliance={appliance})")
    
    url = RestURL.SSE_CONNECTOR
    
    payload = {
        "connector_name": connector_name,
        "zone_name": zone_name,
        "connector_token": connector_token,
        "options": options,
        "opt_download": opt_download,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_uninstall_connector_pods_appliance_and(
    appliance: dict,
) -> dict:
    """
    Uninstall connector, pods from appliance and clears connector bindings
    
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_uninstall_connector_pods_appliance_and(appliance)
    """
    logger.debug(f"delete_uninstall_connector_pods_appliance_and(appliance={appliance})")
    
    url = RestURL.SSE_CONNECTOR
    
    return applianceRestDeleteBySp(url, appliance)


def get_returns_connector_status(
    appliance: dict,
) -> dict:
    """
    Returns connector status
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_connector_status(appliance)
    """
    logger.debug(f"get_returns_connector_status(appliance={appliance})")
    
    url = RestURL.SSE_CONNECTOR_STATUS
    
    return applianceGetBySp(url, appliance)


def get_returns_veth_interface_this_specifically(
    appliance: dict,
) -> dict:
    """
    Returns veth interface details, this is specifically used for SSE Connector.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"get_returns_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    return applianceGetBySp(url, appliance)


def add_save_veth_interface_this_specifically(
    appliance: dict,
    ip_addr: str = "",
    mask: str = "",
    zone_id: int = 0,
    segment_id: int = 0,
    role_id: int = 0,
    label_id: str = "",
) -> dict:
    """
    Save veth interface details, this is specifically used for SSE Connector.
    
    Args:
        appliance: Appliance dict object with session
        ip_addr: IPv4 address assigned to the interface
        mask: mask associated with ip for the interface
        zone_id: Zone id
        segment_id: Segment id or VRF id
        role_id: Role id
        label_id: label id
    
    Returns:
        dict: API response
    
    Example:
        >>> add_save_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"add_save_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    payload = {
        "ip_addr": ip_addr,
        "mask": mask,
        "zone_id": zone_id,
        "segment_id": segment_id,
        "role_id": role_id,
        "label_id": label_id,
    }
    
    return appliancePostBySp(url, payload, appliance)


def remove_veth_interface_this_specifically(
    appliance: dict,
) -> dict:
    """
    Removes veth interface details, this is specifically used for SSE Connector.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> remove_veth_interface_this_specifically(appliance)
    """
    logger.debug(f"remove_veth_interface_this_specifically(appliance={appliance})")
    
    url = RestURL.SSE_INTERFACE
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_connector(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure connector with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_connector("<redacted-ip>", config)
    """
    logger.info(f"Configuring connector on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_connector is a template - customize for your use case")
    return {}
