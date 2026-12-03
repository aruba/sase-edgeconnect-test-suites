"""
Nac REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: nac

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - list_nac_security_configurations_appliance: Lists the NAC Security Configurations of the appliance
    - update_nac_configs: Updates the NAC configs
    - retrieve_list_nac_active_stations: Retrieves the list of NAC active stations
    - retrieve_nac_station_detailed: Retrieves NAC station detailed information
    - add_disconnect_nac_status_one_multiple: Disconnect NAC Status (one or multiple entries)
    - list_nac_history: Lists the NAC History
    - retrieve_nac_history_detail_specific: Retrieves NAC History Detail for a specific MAC address
    - retrieve_list_nac_cached_stations: Retrieves the list of NAC cached stations
    - retrieve_nac_deny_list_stations: Retrieves the NAC deny list stations
    - add_unblock_nac_deny_one_multiple: Unblock NAC deny (one or multiple entries)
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


def list_nac_security_configurations_appliance(
    appliance: dict,
) -> dict:
    """
    Lists the NAC Security Configurations of the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> list_nac_security_configurations_appliance(appliance)
    """
    logger.debug(f"list_nac_security_configurations_appliance(appliance={appliance})")
    
    url = RestURL.NAC
    
    return applianceGetBySp(url, appliance)


def update_nac_configs(
    appliance: dict,
    aaa_profile: Dict[str, Any],
    apply_policies: Dict[str, Any],
    dot1x: Dict[str, Any],
    mac_auth_profile: Dict[str, Any],
    server: Dict[str, Any],
    server_group: Dict[str, Any],
    nac_enable: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Updates the NAC configs
    
    Args:
        appliance: Appliance dict object with session
        aaa_profile: AAA Profile Configuration
        apply_policies: Apply Policies Configuration
        dot1x: 802.1x Configuration
        mac_auth_profile: MAC Configuration
        server: Server Configuration
        server_group: Server Group Configuration
        nac_enable: Enable NAC
    
    Returns:
        dict: API response
    
    Example:
        >>> update_nac_configs(appliance, aaa_profile={...}, apply_policies={...})
    """
    logger.debug(f"update_nac_configs(appliance={appliance})")
    
    url = RestURL.NAC
    
    payload = {
        "aaaProfile": aaa_profile,
        "applyPolicies": apply_policies,
        "dot1x": dot1x,
        "macAuthProfile": mac_auth_profile,
        "server": server,
        "serverGroup": server_group,
        "nacEnable": nac_enable,
    }
    
    return appliancePostBySp(url, payload, appliance)


def retrieve_list_nac_active_stations(
    appliance: dict,
) -> dict:
    """
    Retrieves the list of NAC active stations
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_list_nac_active_stations(appliance)
    """
    logger.debug(f"retrieve_list_nac_active_stations(appliance={appliance})")
    
    url = RestURL.NACD_STATUS
    
    return applianceGetBySp(url, appliance)


def retrieve_nac_station_detailed(
    appliance: dict,
    mac: str,
) -> dict:
    """
    Retrieves NAC station detailed information
    
    Args:
        appliance: Appliance dict object with session
        mac: MAC Address
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_nac_station_detailed(appliance, mac="example")
    """
    logger.debug(f"retrieve_nac_station_detailed(appliance={appliance})")
    
    url = RestURL.NACD_STATUS
    
    payload = {
        "mac": mac,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_disconnect_nac_status_one_multiple(
    appliance: dict,
    macs: List[Dict[str, Any]],
) -> dict:
    """
    Disconnect NAC Status (one or multiple entries)
    
    Args:
        appliance: Appliance dict object with session
        macs: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_disconnect_nac_status_one_multiple(appliance, macs={...})
    """
    logger.debug(f"add_disconnect_nac_status_one_multiple(appliance={appliance})")
    
    url = RestURL.NACD_STATUS_DISCONNECT
    
    payload = {
        "macs": macs,
    }
    
    return appliancePostBySp(url, payload, appliance)


def list_nac_history(
    appliance: dict,
) -> dict:
    """
    Lists the NAC History
    
    
    Returns:
        dict: API response
    
    Example:
        >>> list_nac_history(appliance)
    """
    logger.debug(f"list_nac_history(appliance={appliance})")
    
    url = RestURL.NACD_STATUS_HISTORY
    
    return applianceGetBySp(url, appliance)


def retrieve_nac_history_detail_specific(
    appliance: dict,
    mac: str,
) -> dict:
    """
    Retrieves NAC History Detail for a specific MAC address
    
    Args:
        appliance: Appliance dict object with session
        mac: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_nac_history_detail_specific(appliance, mac="value")
    """
    logger.debug(f"retrieve_nac_history_detail_specific(appliance={appliance}, mac={mac})")
    
    url = RestURL.NACD_STATUS_HISTORY_MAC_DETAIL % (mac)
    
    return applianceGetBySp(url, appliance)


def retrieve_list_nac_cached_stations(
    appliance: dict,
) -> dict:
    """
    Retrieves the list of NAC cached stations
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_list_nac_cached_stations(appliance)
    """
    logger.debug(f"retrieve_list_nac_cached_stations(appliance={appliance})")
    
    url = RestURL.NACD_STATUS_CACHED
    
    return applianceGetBySp(url, appliance)


def retrieve_nac_deny_list_stations(
    appliance: dict,
) -> dict:
    """
    Retrieves the NAC deny list stations
    
    
    Returns:
        dict: API response
    
    Example:
        >>> retrieve_nac_deny_list_stations(appliance)
    """
    logger.debug(f"retrieve_nac_deny_list_stations(appliance={appliance})")
    
    url = RestURL.NACD_STATUS_DENY
    
    return applianceGetBySp(url, appliance)


def add_unblock_nac_deny_one_multiple(
    appliance: dict,
    macs: List[Dict[str, Any]],
) -> dict:
    """
    Unblock NAC deny (one or multiple entries)
    
    Args:
        appliance: Appliance dict object with session
        macs: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_unblock_nac_deny_one_multiple(appliance, macs={...})
    """
    logger.debug(f"add_unblock_nac_deny_one_multiple(appliance={appliance})")
    
    url = RestURL.NACD_STATUS_UNBLOCK
    
    payload = {
        "macs": macs,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_nac(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure nac with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_nac("<redacted-ip>", config)
    """
    logger.info(f"Configuring nac on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_nac is a template - customize for your use case")
    return {}

