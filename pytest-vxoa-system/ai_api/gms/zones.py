"""
Zones REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: zones

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_all_zones: Returns all Zones defined in Orchestrator
    - save_zones: Add/Edit Zones
    - get_zone_firewall_config: Returns End to End Zone Based Firewall Config
    - set_zone_firewall_config: Add/Edit End to End Zone Based Firewall Config
    - get_next_zone_id: Returns Next Id that should be assigned to a new Zone
    - set_next_zone_id: Update Next Id
    - get_vrf_segment_zone_map: Returns vrfSegmentZoneMap details
    - get_vrf_zone_map: Returns vrf firewall zones map
    
    Helper Functions:
    - get_zone_by_name: Get zone by name
    - get_zone_by_id: Get zone by ID
    - zone_exists: Check if zone exists
    - create_zone: Create a new security zone
    - delete_zone: Delete a zone
    - create_standard_zones: Create standard firewall zones
    - enable_zone_firewall: Enable end-to-end zone-based firewall
    - disable_zone_firewall: Disable end-to-end zone-based firewall
    - enable_e2e_zbf: Enable/disable end-to-end Zone-Based Firewall with wait
    - assign_zone_to_vrf: Assign zone to VRF/segment
    - get_trusted_zone: Get trusted zone
    - get_untrusted_zone: Get untrusted zone
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_all_zones() -> dict:
    """
    Returns all Zones defined in Orchestrator.
    
    Returns:
        dict: API response containing all zones
        
    Example:
        >>> zones = get_all_zones()
        >>> for zone_id, zone_data in zones.items():
        ...     print(f"Zone {zone_id}: {zone_data.get('name')}")
    """
    logger.debug("Retrieving all zones from Orchestrator")
    url = GmsRestURL.ZONES1
    
    result = getGmsRestSession(url)
    logger.info(f"Retrieved {len(result) if isinstance(result, dict) else 0} zones")
    return result


def save_zones(data: dict) -> dict:
    """
    Add or Edit Zones.
    
    Args:
        data: Request payload dict containing zone configuration.
              Typically a dictionary with zone IDs as keys.
    
    Returns:
        dict: API response
        
    Example:
        >>> zones_config = {
        ...     "1": {"name": "Trusted", "description": "Trusted zone"},
        ...     "2": {"name": "Untrusted", "description": "Untrusted zone"}
        ... }
        >>> save_zones(zones_config)
    """
    logger.info(f"Saving zones configuration with {len(data)} zone(s)")
    url = GmsRestURL.ZONES1
    
    result = postGmsRestSession(url, data)
    logger.debug("Zones configuration saved successfully")
    return result


def get_zone_firewall_config() -> dict:
    """
    Get End-to-End Zone Based Firewall configuration status.
    
    Returns:
        dict: API response containing firewall config (typically {"enable": bool})
        
    Example:
        >>> config = get_zone_firewall_config()
        >>> is_enabled = config.get('enable', False)
    """
    logger.debug("Retrieving zone-based firewall configuration")
    url = GmsRestURL.ZONES_EE_ENABLE
    
    return getGmsRestSession(url)


def set_zone_firewall_config(enable: bool) -> dict:
    """
    Enable or disable End-to-End Zone Based Firewall.
    
    Args:
        enable: True to enable zone-based firewall, False to disable
    
    Returns:
        dict: API response
        
    Example:
        >>> set_zone_firewall_config(True)  # Enable zone-based firewall
    """
    logger.info(f"{'Enabling' if enable else 'Disabling'} zone-based firewall")
    url = GmsRestURL.ZONES_EE_ENABLE
    
    payload = {
        "enable": enable,
    }
    
    result = postGmsRestSession(url, payload)
    logger.debug(f"Zone-based firewall {'enabled' if enable else 'disabled'}")
    return result


def get_next_zone_id() -> dict:
    """
    Get the next zone ID that should be assigned to a new Zone.
    
    Returns:
        dict: API response containing next available zone ID
        
    Example:
        >>> next_id_data = get_next_zone_id()
        >>> next_id = next_id_data.get('nextId')
    """
    logger.debug("Retrieving next available zone ID")
    url = GmsRestURL.ZONES_NEXT_ID
    
    return getGmsRestSession(url)


def set_next_zone_id(next_id: int) -> dict:
    """
    Update the next zone ID.
    
    Args:
        next_id: Next zone ID to use
    
    Returns:
        dict: API response
        
    Example:
        >>> set_next_zone_id(100)  # Set next zone ID to 100
    """
    logger.debug(f"Setting next zone ID to: {next_id}")
    url = GmsRestURL.ZONES_NEXT_ID
    
    payload = {
        "nextId": next_id,
    }
    
    return postGmsRestSession(url, payload)


def get_vrf_segment_zone_map() -> dict:
    """
    Get VRF segment to zone mapping details.
    
    Returns:
        dict: API response containing VRF segment zone map
        
    Example:
        >>> vrf_zone_map = get_vrf_segment_zone_map()
    """
    logger.debug("Retrieving VRF segment zone map")
    url = GmsRestURL.VRF_SEGMENT_ZONES_MAP
    
    return getGmsRestSession(url)


def get_vrf_zone_map() -> dict:
    """
    Get VRF to firewall zones mapping.
    
    Returns:
        dict: API response containing VRF firewall zones map
        
    Example:
        >>> vrf_zones = get_vrf_zone_map()
    """
    logger.debug("Retrieving VRF zones map")
    url = GmsRestURL.VRF_ZONES_MAP
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Domain-specific zone management
# ============================================================================


def get_zone_by_name(name: str) -> Optional[Dict[str, Any]]:
    """
    Get zone by name.
    
    Args:
        name: Name of the zone (e.g., "Trusted", "Untrusted", "DMZ")
    
    Returns:
        dict: Zone data (id and details) if found, None otherwise
    
    Example:
        >>> zone = get_zone_by_name("Trusted")
        >>> if zone:
        ...     print(f"Zone ID: {zone['id']}, Name: {zone['name']}")
    """
    logger.debug(f"Looking up zone by name: {name}")
    
    all_zones = get_all_zones()
    
    # Zones are returned as dict with zone IDs as keys
    if isinstance(all_zones, dict):
        for zone_id, zone_data in all_zones.items():
            if isinstance(zone_data, dict) and zone_data.get("name") == name:
                logger.debug(f"Found zone '{name}' with ID: {zone_id}")
                return {"id": zone_id, **zone_data}
    
    logger.debug(f"Zone '{name}' not found")
    return None


def get_zone_by_id(zone_id: str) -> Optional[Dict[str, Any]]:
    """
    Get zone by ID.
    
    Args:
        zone_id: Zone ID
    
    Returns:
        dict: Zone data if found, None otherwise
    
    Example:
        >>> zone = get_zone_by_id("1")
    """
    logger.debug(f"Looking up zone by ID: {zone_id}")
    
    all_zones = get_all_zones()
    
    if isinstance(all_zones, dict) and zone_id in all_zones:
        logger.debug(f"Found zone ID '{zone_id}'")
        return {"id": zone_id, **all_zones[zone_id]}
    
    logger.debug(f"Zone ID '{zone_id}' not found")
    return None


def zone_exists(name: str) -> bool:
    """
    Check if zone exists by name.
    
    Args:
        name: Zone name to check
    
    Returns:
        bool: True if exists, False otherwise
    
    Example:
        >>> if zone_exists("Trusted"):
        ...     print("Trusted zone is configured")
    """
    result = get_zone_by_name(name)
    exists = result is not None
    logger.debug(f"Zone '{name}' exists: {exists}")
    return exists


def create_zone(zone_id: str, name: str, description: str = "") -> dict:
    """
    Create a new security zone.
    
    Args:
        zone_id: Zone ID (e.g., "1", "2", "3")
        name: Zone name (e.g., "Trusted", "Untrusted", "DMZ")
        description: Optional description
    
    Returns:
        dict: API response
    
    Example:
        >>> create_zone("1", "Trusted", "Internal trusted network")
        >>> create_zone("2", "Untrusted", "External untrusted network")
    """
    logger.info(f"Creating zone '{name}' with ID '{zone_id}'")
    
    # Get existing zones and add the new one
    existing_zones = get_all_zones()
    if not isinstance(existing_zones, dict):
        existing_zones = {}
    
    new_zone = {
        "name": name,
        "description": description
    }
    
    existing_zones[zone_id] = new_zone
    
    result = save_zones(existing_zones)
    logger.debug(f"Zone '{name}' created successfully")
    return result


def delete_zone(zone_id: str) -> dict:
    """
    Delete a zone.
    
    Args:
        zone_id: Zone ID to delete
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_zone("3")  # Delete zone with ID "3"
    """
    logger.info(f"Deleting zone with ID '{zone_id}'")
    
    existing_zones = get_all_zones()
    if not isinstance(existing_zones, dict):
        logger.warning("No zones found to delete")
        return {}
    
    if zone_id in existing_zones:
        del existing_zones[zone_id]
        result = save_zones(existing_zones)
        logger.debug(f"Zone '{zone_id}' deleted successfully")
        return result
    else:
        logger.warning(f"Zone '{zone_id}' not found")
        return {}


def create_standard_zones() -> dict:
    """
    Create standard firewall zones (Trusted, Untrusted).
    
    Returns:
        dict: API response
    
    Example:
        >>> create_standard_zones()  # Creates Trusted and Untrusted zones
    """
    logger.info("Creating standard firewall zones")
    
    standard_zones = {
        "1": {
            "name": "Trusted",
            "description": "Trusted zone for internal network"
        },
        "2": {
            "name": "Untrusted",
            "description": "Untrusted zone for external network"
        }
    }
    
    result = save_zones(standard_zones)
    logger.info("Standard zones (Trusted, Untrusted) created")
    return result


def enable_zone_firewall() -> dict:
    """
    Enable end-to-end zone-based firewall.
    
    Returns:
        dict: API response
    
    Example:
        >>> enable_zone_firewall()
    """
    logger.info("Enabling zone-based firewall")
    return set_zone_firewall_config(True)


def disable_zone_firewall() -> dict:
    """
    Disable end-to-end zone-based firewall.
    
    Returns:
        dict: API response
    
    Example:
        >>> disable_zone_firewall()
    """
    logger.info("Disabling zone-based firewall")
    return set_zone_firewall_config(False)


def enable_e2e_zbf(enable: bool = True, wait_time: int = 60) -> None:
    """
    Enable or disable end-to-end Zone-Based Firewall (ZBF).
    
    This is required for VRF builds to properly enforce zone-based security policies.
    Waits for settings to propagate to all appliances.
    
    Args:
        enable: True to enable, False to disable (default: True)
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> enable_e2e_zbf()  # Enable
        >>> enable_e2e_zbf(enable=False)  # Disable
        >>> enable_e2e_zbf(enable=True, wait_time=120)
    """
    import time
    
    action = "Enabling" if enable else "Disabling"
    logger.info(f"{action} end-to-end Zone-Based Firewall")
    
    zone_e2e_data = {"enable": enable}
    postGmsRestSession(GmsRestURL.ZONES_EE_ENABLE, zone_e2e_data)
    
    logger.info(f"Waiting {wait_time} seconds for zone settings to propagate")
    time.sleep(wait_time)
    
    status = "enabled" if enable else "disabled"
    logger.info(f"End-to-end Zone-Based Firewall {status} successfully")


def get_trusted_zone() -> Optional[Dict[str, Any]]:
    """
    Get the Trusted zone.
    
    Returns:
        dict: Trusted zone data if found, None otherwise
    
    Example:
        >>> trusted = get_trusted_zone()
    """
    logger.debug("Retrieving Trusted zone")
    return get_zone_by_name("Trusted")


def get_untrusted_zone() -> Optional[Dict[str, Any]]:
    """
    Get the Untrusted zone.
    
    Returns:
        dict: Untrusted zone data if found, None otherwise
    
    Example:
        >>> untrusted = get_untrusted_zone()
    """
    logger.debug("Retrieving Untrusted zone")
    return get_zone_by_name("Untrusted")

