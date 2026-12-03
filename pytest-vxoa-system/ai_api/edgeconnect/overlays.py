"""
Overlays REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: overlays

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_overlays_stored_appliance: Get the overlays stored in the appliance
    - add_and_update_multiple_overlays: Add and update multiple overlays for the appliance
    - delete_overlay_appliance: Deletes the overlay from the appliance.
    - get_returns_one_overlay_that_has: Returns one overlay that has the id of the passed overlayId parameter
    - add_overlays3_config: 
    - delete_multiple_overlays: Deletes multiple overlays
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


def get_overlays_stored_appliance(
    appliance: dict,
) -> dict:
    """
    Get the overlays stored in the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_overlays_stored_appliance(appliance)
    """
    logger.debug(f"get_overlays_stored_appliance(appliance={appliance})")
    
    url = RestURL.OVERLAYS_CONFIG
    
    return applianceGetBySp(url, appliance)


def add_and_update_multiple_overlays(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add and update multiple overlays for the appliance
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_and_update_multiple_overlays(appliance)
    """
    logger.debug(f"add_and_update_multiple_overlays(appliance={appliance})")
    
    url = RestURL.OVERLAYS_CONFIG
    
    
    return appliancePostBySp(url, data, appliance)


def delete_overlay_appliance(
    appliance: dict,
    overlay_id: str,
) -> dict:
    """
    Deletes the overlay from the appliance.
    
    Args:
        appliance: Appliance dict object with session
        overlay_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_overlay_appliance(appliance, overlay_id="value")
    """
    logger.debug(f"delete_overlay_appliance(appliance={appliance}, overlay_id={overlay_id})")
    
    url = RestURL.OVERLAYS3_CONFIG_OVERLAY_ID % (overlay_id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_returns_one_overlay_that_has(
    appliance: dict,
    overlay_id: str,
) -> dict:
    """
    Returns one overlay that has the id of the passed overlayId parameter
    
    Args:
        appliance: Appliance dict object with session
        overlay_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_one_overlay_that_has(appliance, overlay_id="value")
    """
    logger.debug(f"get_returns_one_overlay_that_has(appliance={appliance}, overlay_id={overlay_id})")
    
    url = RestURL.OVERLAYS3_CONFIG_OVERLAY_ID % (overlay_id)
    
    return applianceGetBySp(url, appliance)


def add_overlays3_config(
    appliance: dict,
    overlay_id: str,
    bonding_policy: float = 0.0,
    boost_traffic: bool = False,
    brownout_thresholds: Optional[Dict[str, Any]] = None,
    disqualify_behavior: float = 0.0,
    fec_wait_time: float = 0.0,
    id: str = "",
    internet_policy: Optional[Dict[str, Any]] = None,
    link_reorder_frequency: float = 0.0,
    match: Optional[Dict[str, Any]] = None,
    max_fec_percentage: float = 0.0,
    max_poc_wait: float = 0.0,
    min_fec_percentage: float = 0.0,
    min_poc_wait: float = 0.0,
    name: str = "",
    overlay_fallback_option: float = 0.0,
    path_loading: float = 0.0,
    topology: Optional[Dict[str, Any]] = None,
    traffic_class: str = "",
    use_backup_on_brownout: bool = False,
    use_secondary_on_brownout: bool = False,
    wan_label_map: Optional[Dict[str, Any]] = None,
    wan_ports: Optional[Dict[str, Any]] = None,
    zone_id: float = 0.0,
) -> dict:
    """
    No description available
    
    Args:
        appliance: Appliance dict object with session
        overlay_id: Path parameter
        bonding_policy: The number of the bonding policy for the overlay. 1 - high availability, 2 - ...
        boost_traffic: Whether or not to boost the traffic of this overlay. 
        brownout_thresholds: No description
        disqualify_behavior: Remove link on overlay or underlay brownout, 1 for On Overlay Brownout, 2 for...
        fec_wait_time: FEC wait time in millisecond
        id: The id of the overlay.
        internet_policy: No description
        link_reorder_frequency: Link reorder speed, 1 for Aggressive, 2 for Moderate, 3 for Conservative
        match: No description
        max_fec_percentage: Maximum FEC radio in percentage
        max_poc_wait: Maximum packet reorder wait time in millisecond
        min_fec_percentage: Minimum FEC radio in percentage
        min_poc_wait: Minimum packet reorder wait time in millisecond
        name: The name of the overlay. 
        overlay_fallback_option: The fallback option of the overlay.
        path_loading: The number of the path loading policy for the overlay. 1 - balance by link ca...
        topology: No description
        traffic_class: The shaper traffic class to use in the overlay. 
        use_backup_on_brownout: Use the backup WAN ports when the primary WAN ports meet the brownout conditi...
        use_secondary_on_brownout: Use the secondary WAN ports when the primary WAN ports meet the brownout cond...
        wan_label_map: No description
        wan_ports: No description
        zone_id: Zone Id for this overlay
    
    Returns:
        dict: API response
    
    Example:
        >>> add_overlays3_config(appliance, overlay_id="value")
    """
    logger.debug(f"add_overlays3_config(appliance={appliance}, overlay_id={overlay_id})")
    
    url = RestURL.OVERLAYS3_CONFIG_OVERLAY_ID % (overlay_id)
    
    payload = {
        "bondingPolicy": bonding_policy,
        "boostTraffic": boost_traffic,
        "brownoutThresholds": brownout_thresholds,
        "disqualifyBehavior": disqualify_behavior,
        "fecWaitTime": fec_wait_time,
        "id": id,
        "internetPolicy": internet_policy,
        "linkReorderFrequency": link_reorder_frequency,
        "match": match,
        "maxFecPercentage": max_fec_percentage,
        "maxPOCWait": max_poc_wait,
        "minFecPercentage": min_fec_percentage,
        "minPOCWait": min_poc_wait,
        "name": name,
        "overlayFallbackOption": overlay_fallback_option,
        "pathLoading": path_loading,
        "topology": topology,
        "trafficClass": traffic_class,
        "useBackupOnBrownout": use_backup_on_brownout,
        "useSecondaryOnBrownout": use_secondary_on_brownout,
        "wanLabelMap": wan_label_map,
        "wanPorts": wan_ports,
        "zoneId": zone_id,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_overlays(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Deletes multiple overlays
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_overlays(appliance)
    """
    logger.debug(f"delete_multiple_overlays(appliance={appliance})")
    
    url = RestURL.OVERLAYS3_CONFIG_DELETE_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_overlay(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure overlay with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_overlay("<redacted-ip>", config)
    """
    logger.info(f"Configuring overlay on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_overlay is a template - customize for your use case")
    return {}

