"""
Wccp REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: wccp

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_wccp_service_groups: Get WCCP service groups settings.
    - modify_current_wccp_service_groups: Modify the current WCCP service groups settings.
    - get_wccp_service_group_groupid: Get WCCP service group {groupId} settings.
    - modify_wccp_service_group_groupid: Modify WCCP service group {groupId} settings.
    - get_wccp_system: Get WCCP system settings.
    - modify_current_wccp_system: Modify the current WCCP system settings.
    - get_wccp_state: Get WCCP state.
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


def get_wccp_service_groups(
    appliance: dict,
) -> dict:
    """
    Get WCCP service groups settings.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_wccp_service_groups(appliance)
    """
    logger.debug(f"get_wccp_service_groups(appliance={appliance})")
    
    url = RestURL.WCCP
    
    return applianceGetBySp(url, appliance)


def modify_current_wccp_service_groups(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Modify the current WCCP service groups settings.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_wccp_service_groups(appliance)
    """
    logger.debug(f"modify_current_wccp_service_groups(appliance={appliance})")
    
    url = RestURL.WCCP
    
    
    return appliancePostBySp(url, data, appliance)


def get_wccp_service_group_groupid(
    appliance: dict,
    group_id: str,
) -> dict:
    """
    Get WCCP service group {groupId} settings.
    
    Args:
        appliance: Appliance dict object with session
        group_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_wccp_service_group_groupid(appliance, group_id="value")
    """
    logger.debug(f"get_wccp_service_group_groupid(appliance={appliance}, group_id={group_id})")
    
    url = RestURL.WCCP_CONFIG_GROUP_GROUP_ID % (group_id)
    
    return applianceGetBySp(url, appliance)


def modify_wccp_service_group_groupid(
    appliance: dict,
    group_id: str,
    assign_detail: str = "",
    assign_method: str = "",
    compatibility: str = "",
    encap: str = "",
    force_l2_return: bool = False,
    hash_dst_ip: bool = False,
    hash_dst_port: bool = False,
    hash_src_ip: bool = False,
    hash_src_port: bool = False,
    interface: str = "",
    mask_dst_ip: int = 0,
    mask_dst_port: int = 0,
    mask_src_ip: int = 0,
    mask_src_port: int = 0,
    password: str = "",
    priority: int = 0,
    protocol: str = "",
    router: Optional[Dict[str, Any]] = None,
    self: int = 0,
    weight: int = 0,
) -> dict:
    """
    Modify WCCP service group {groupId} settings.
    
    Args:
        appliance: Appliance dict object with session
        group_id: Path parameter
        assign_detail: WCCP service group assignment detail
        assign_method: Assignment Method
        compatibility: WCCP service group compatibility mode. Valid values: ios, nexus
        encap: WCCP service group forwarding method
        force_l2_return: WCCP service group force l2 return
        hash_dst_ip: WCCP service group hash destination ip
        hash_dst_port: WCCP service group hash destination port
        hash_src_ip: WCCP service group hash source ip
        hash_src_port: WCCP service group hash source port
        interface: WCCP service group interface.
        mask_dst_ip: WCCP service group mask destination ip
        mask_dst_port: WCCP service group mask destination port
        mask_src_ip: WCCP service group mask source ip
        mask_src_port: WCCP service group mask source port
        password: WCCP service group password
        priority: WCCP service group priority. Valid range: [0, 255].
        protocol: WCCP service group protocol
        router: WCCP service group router information.
        self: Integer value of service group Id
        weight: WCCP service group weight
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_wccp_service_group_groupid(appliance, group_id="value")
    """
    logger.debug(f"modify_wccp_service_group_groupid(appliance={appliance}, group_id={group_id})")
    
    url = RestURL.WCCP_CONFIG_GROUP_GROUP_ID % (group_id)
    
    payload = {
        "assign_detail": assign_detail,
        "assign_method": assign_method,
        "compatibility": compatibility,
        "encap": encap,
        "force_l2_return": force_l2_return,
        "hash_dst_ip": hash_dst_ip,
        "hash_dst_port": hash_dst_port,
        "hash_src_ip": hash_src_ip,
        "hash_src_port": hash_src_port,
        "interface": interface,
        "mask_dst_ip": mask_dst_ip,
        "mask_dst_port": mask_dst_port,
        "mask_src_ip": mask_src_ip,
        "mask_src_port": mask_src_port,
        "password": password,
        "priority": priority,
        "protocol": protocol,
        "router": router,
        "self": self,
        "weight": weight,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_wccp_system(
    appliance: dict,
) -> dict:
    """
    Get WCCP system settings.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_wccp_system(appliance)
    """
    logger.debug(f"get_wccp_system(appliance={appliance})")
    
    url = RestURL.WCCP_CONFIG_SYSTEM
    
    return applianceGetBySp(url, appliance)


def modify_current_wccp_system(
    appliance: dict,
    enable: bool = False,
    mcast_ttl: int = 0,
) -> dict:
    """
    Modify the current WCCP system settings.
    
    Args:
        appliance: Appliance dict object with session
        enable: No description
        mcast_ttl: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_current_wccp_system(appliance, enable=True)
    """
    logger.debug(f"modify_current_wccp_system(appliance={appliance})")
    
    url = RestURL.WCCP_CONFIG_SYSTEM
    
    payload = {
        "enable": enable,
        "mcast_ttl": mcast_ttl,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_wccp_state(
    appliance: dict,
) -> dict:
    """
    Get WCCP state.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_wccp_state(appliance)
    """
    logger.debug(f"get_wccp_state(appliance={appliance})")
    
    url = RestURL.WCCP_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_wccp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure wccp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_wccp("<redacted-ip>", config)
    """
    logger.info(f"Configuring wccp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_wccp is a template - customize for your use case")
    return {}

