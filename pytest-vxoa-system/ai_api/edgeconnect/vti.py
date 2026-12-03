"""
Vti REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: vti

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_config_vti_interfaces: Get config of vti interfaces.
    - modify_config_vti_interfaces: Modify the config of vti interfaces
    - delete_vti_interface_vtiname: Delete vti interface {vtiName}.
    - get_vti_interface_vtiname: Get vti interface {vtiName}.
    - update_create_vti_interface_vtiname: Update or create vti interface {vtiName}.
    - add_multiple_virtualif_vtis: Add or modify multiple config of vti interfaces
    - delete_multiple_virtualif_vtis: Delete multiple config of vti interfaces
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


def get_config_vti_interfaces(
    appliance: dict,
) -> dict:
    """
    Get config of vti interfaces.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_config_vti_interfaces(appliance)
    """
    logger.debug(f"get_config_vti_interfaces(appliance={appliance})")
    
    url = RestURL.VTI
    
    return applianceGetBySp(url, appliance)


def modify_config_vti_interfaces(
    appliance: dict,
    vti0: Optional[Dict[str, Any]] = None,
    vti1: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify the config of vti interfaces
    
    Args:
        appliance: Appliance dict object with session
        vti0: No description
        vti1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_config_vti_interfaces(appliance)
    """
    logger.debug(f"modify_config_vti_interfaces(appliance={appliance})")
    
    url = RestURL.VTI
    
    payload = {
        "vti0": vti0,
        "vti1": vti1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_vti_interface_vtiname(
    appliance: dict,
    vti_name: str,
) -> dict:
    """
    Delete vti interface {vtiName}.
    
    Args:
        appliance: Appliance dict object with session
        vti_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_vti_interface_vtiname(appliance, vti_name="value")
    """
    logger.debug(f"delete_vti_interface_vtiname(appliance={appliance}, vti_name={vti_name})")
    
    url = RestURL.VTI_DELETE % (vti_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_vti_interface_vtiname(
    appliance: dict,
    vti_name: str,
) -> dict:
    """
    Get vti interface {vtiName}.
    
    Args:
        appliance: Appliance dict object with session
        vti_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_vti_interface_vtiname(appliance, vti_name="value")
    """
    logger.debug(f"get_vti_interface_vtiname(appliance={appliance}, vti_name={vti_name})")
    
    url = RestURL.VTI_DELETE % (vti_name)
    
    return applianceGetBySp(url, appliance)


def update_create_vti_interface_vtiname(
    appliance: dict,
    vti_name: str,
    gms_marked: bool,
    ipaddr: str,
    ipaddr_alias: str,
    label: str,
    label_alias: str,
    nmask: float,
    nmask_alias: float,
    side: str,
    tunnel: str,
    admin: bool,
    behind_nat: str,
    auto_distribute: bool,
    vrf_id: float,
    zone: float,
) -> dict:
    """
    Update or create vti interface {vtiName}.
    
    Args:
        appliance: Appliance dict object with session
        vti_name: Path parameter
        gms_marked: whether this resource is created by Orchestrator
        ipaddr: ip address
        ipaddr_alias: ip address alias
        label: label id
        label_alias: label alias
        nmask: mask
        nmask_alias: mask alias
        side: 'lan' or 'wan'
        tunnel: passthrough tunnel name
        admin: admin status
        behind_nat: behind nat
        auto_distribute: auto distribute
        vrf_id: routing segmentation id
        zone: zone id
    
    Returns:
        dict: API response
    
    Example:
        >>> update_create_vti_interface_vtiname(appliance, vti_name="value", gms_marked=True, ipaddr="example")
    """
    logger.debug(f"update_create_vti_interface_vtiname(appliance={appliance}, vti_name={vti_name})")
    
    url = RestURL.VTI_DELETE % (vti_name)
    
    payload = {
        "gms_marked": gms_marked,
        "ipaddr": ipaddr,
        "ipaddr_alias": ipaddr_alias,
        "label": label,
        "label_alias": label_alias,
        "nmask": nmask,
        "nmask_alias": nmask_alias,
        "side": side,
        "tunnel": tunnel,
        "admin": admin,
        "behindNat": behind_nat,
        "auto_distribute": auto_distribute,
        "vrf_id": vrf_id,
        "zone": zone,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_multiple_virtualif_vtis(
    appliance: dict,
    vti0: Optional[Dict[str, Any]] = None,
    vti1: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add or modify multiple config of vti interfaces
    
    Args:
        appliance: Appliance dict object with session
        vti0: No description
        vti1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_multiple_virtualif_vtis(appliance)
    """
    logger.debug(f"add_multiple_virtualif_vtis(appliance={appliance})")
    
    url = RestURL.VIRTUALIF_VTIS_ADD_MULTIPLE
    
    payload = {
        "vti0": vti0,
        "vti1": vti1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_virtualif_vtis(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete multiple config of vti interfaces
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_virtualif_vtis(appliance)
    """
    logger.debug(f"delete_multiple_virtualif_vtis(appliance={appliance})")
    
    url = RestURL.VIRTUALIF_VTIS_DELETE_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_vti(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure vti with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_vti("<redacted-ip>", config)
    """
    logger.info(f"Configuring vti on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_vti is a template - customize for your use case")
    return {}
