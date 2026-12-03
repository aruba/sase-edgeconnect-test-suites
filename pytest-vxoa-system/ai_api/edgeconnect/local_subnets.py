"""
Local Subnets REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: localSubnets

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_api_find_preferred_routes_based: Api to find the preferred routes based on the posted entries
    - get_routing_peers: Gets routing peers information.
    - get_configured_learned_subnets_remote: Gets all configured, learned subnets from remote Ecorg appliances and automatically learned local subnets.
    - get_segments_configured_learned_subnets: Gets all segments configured, learned subnets from remote Ecorg appliances and automatically learned local subnets
    - get_specified_segment_configured_learned: Gets specified segment configured, learned subnets from remote Ecorg appliances and automatically learned local subnets.
    - get_configured_local_subnets_only: Get configured local subnets only.
    - add_delete_configured_local_subnets: Add or delete configured local subnets
    - add_multiple_subnets3_configured: Adds routes to existing routes
    - delete_multiple_subnets3_configured: Deletes routes specified in the Array.
    - get_configured_subnets_specified_segment: Get configured subnets of a specified segment.
    - add_delete_configured_subnets_specified: Add or delete configured subnets of a specified segment.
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


def add_api_find_preferred_routes_based(
    appliance: dict,
    ip_address: str,
    in_port: str = "",
    overlay_id: float = 0.0,
    segment_name: str = "",
) -> dict:
    """
    Api to find the preferred routes based on the posted entries
    
    Args:
        appliance: Appliance dict object with session
        ip_address: ipAddress
        in_port: Incoming traffic direction. possible values are l2w(from lan) or w2l(from wan...
        overlay_id: overlayId. Specify zero for any overlays
        segment_name: It is an optional property. Should specify only if VRF is enabled. default va...
    
    Returns:
        dict: API response
    
    Example:
        >>> add_api_find_preferred_routes_based(appliance, ip_address="example")
    """
    logger.debug(f"add_api_find_preferred_routes_based(appliance={appliance})")
    
    url = RestURL.ROUTES_PREFERRED_ROUTE
    
    payload = {
        "ipAddress": ip_address,
        "inPort": in_port,
        "overlayId": overlay_id,
        "segmentName": segment_name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_routing_peers(
    appliance: dict,
) -> dict:
    """
    Gets routing peers information.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_routing_peers(appliance)
    """
    logger.debug(f"get_routing_peers(appliance={appliance})")
    
    url = RestURL.SUBNETS_STATE_PEERSINFO
    
    return applianceGetBySp(url, appliance)


def get_configured_learned_subnets_remote(
    appliance: dict,
) -> dict:
    """
    Gets all configured, learned subnets from remote Ecorg appliances and automatically learned local subnets.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_configured_learned_subnets_remote(appliance)
    """
    logger.debug(f"get_configured_learned_subnets_remote(appliance={appliance})")
    
    url = RestURL.SUBNETS3_ALL
    
    return applianceGetBySp(url, appliance)


def get_segments_configured_learned_subnets(
    appliance: dict,
) -> dict:
    """
    Gets all segments configured, learned subnets from remote Ecorg appliances and automatically learned local subnets
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_segments_configured_learned_subnets(appliance)
    """
    logger.debug(f"get_segments_configured_learned_subnets(appliance={appliance})")
    
    url = RestURL.SUBNETS3_ALL_VRFS
    
    return applianceGetBySp(url, appliance)


def get_specified_segment_configured_learned(
    appliance: dict,
    vrf_id: str,
) -> dict:
    """
    Gets specified segment configured, learned subnets from remote Ecorg appliances and automatically learned local subnets.
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specified_segment_configured_learned(appliance, vrf_id="value")
    """
    logger.debug(f"get_specified_segment_configured_learned(appliance={appliance}, vrf_id={vrf_id})")
    
    url = RestURL.VRF_SUBNETS3_ALL % (vrf_id)
    
    return applianceGetBySp(url, appliance)


def get_configured_local_subnets_only(
    appliance: dict,
) -> dict:
    """
    Get configured local subnets only.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_configured_local_subnets_only(appliance)
    """
    logger.debug(f"get_configured_local_subnets_only(appliance={appliance})")
    
    url = RestURL.SUBNETS3_CONFIGURED
    
    return applianceGetBySp(url, appliance)


def add_delete_configured_local_subnets(
    appliance: dict,
    prefix: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add or delete configured local subnets
    
    Args:
        appliance: Appliance dict object with session
        prefix: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_delete_configured_local_subnets(appliance)
    """
    logger.debug(f"add_delete_configured_local_subnets(appliance={appliance})")
    
    url = RestURL.SUBNETS3_CONFIGURED
    
    payload = {
        "prefix": prefix,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_multiple_subnets3_configured(
    appliance: dict,
    ip_address: str,
    nhop: Dict[str, Any],
) -> dict:
    """
    Adds routes to existing routes
    
    Args:
        appliance: Appliance dict object with session
        ip_address: Dynamic key: x.x.x.x/x
        nhop: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_multiple_subnets3_configured(appliance, nhop={...})
    """
    logger.debug(f"add_multiple_subnets3_configured(appliance={appliance})")
    
    url = RestURL.SUBNETS3_CONFIGURED_ADDMULTIPLE
    
    # Build payload with dynamic key
    data = {
        ip_address: {
            "nhop": nhop,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


def delete_multiple_subnets3_configured(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Deletes routes specified in the Array.
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_subnets3_configured(appliance)
    """
    logger.debug(f"delete_multiple_subnets3_configured(appliance={appliance})")
    
    url = RestURL.SUBNETS3_CONFIGURED_DELETE_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


def get_configured_subnets_specified_segment(
    appliance: dict,
    vrf_id: str,
) -> dict:
    """
    Get configured subnets of a specified segment.
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_configured_subnets_specified_segment(appliance, vrf_id="value")
    """
    logger.debug(f"get_configured_subnets_specified_segment(appliance={appliance}, vrf_id={vrf_id})")
    
    url = RestURL.VRF_SUBNETS3_CONFIGURED % (vrf_id)
    
    return applianceGetBySp(url, appliance)


def add_delete_configured_subnets_specified(
    appliance: dict,
    vrf_id: str,
    prefix: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add or delete configured subnets of a specified segment.
    
    Args:
        appliance: Appliance dict object with session
        vrf_id: Path parameter
        prefix: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_delete_configured_subnets_specified(appliance, vrf_id="value")
    """
    logger.debug(f"add_delete_configured_subnets_specified(appliance={appliance}, vrf_id={vrf_id})")
    
    url = RestURL.VRF_SUBNETS3_CONFIGURED % (vrf_id)
    
    payload = {
        "prefix": prefix,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def add_local_subnets_bulk(
    appliance: dict,
    subnets: List[Dict[str, Any]]
) -> dict:
    """
    Add multiple local subnets in a single API call (scale test optimized).
    
    This helper properly utilizes the bulk endpoint for efficient subnet provisioning.
    Use this instead of calling add_multiple_subnets3_configured() in a loop.
    
    Args:
        appliance: Appliance dict object with session
        subnets: List of subnet configurations, each dict must contain:
            - ip_address: IP address/prefix in CIDR format like "<redacted-ip>/24" (required)
            - nhop: Next-hop dictionary with routing information (required)
    
    Returns:
        dict: API response
    
    Example:
        >>> # Add 3 subnets in one call
        >>> subnets = [
        >>>     {"ip_address": "<redacted-ip>/24", "nhop": {"interface": "wan0", "gateway": "<redacted-ip>"}},
        >>>     {"ip_address": "<redacted-ip>/24", "nhop": {"interface": "wan0", "gateway": "<redacted-ip>"}},
        >>>     {"ip_address": "<redacted-ip>/16", "nhop": {"interface": "lan0", "gateway": ""}}
        >>> ]
        >>> add_local_subnets_bulk(appliance, subnets)
        
        >>> # Scale test: 64 subnets
        >>> base_nhop = {"interface": "wan0", "gateway": "<redacted-ip>"}
        >>> subnets = [
        >>>     {"ip_address": f"192.168.{i}.0/24", "nhop": base_nhop}
        >>>     for i in range(1, 65)
        >>> ]
        >>> result = add_local_subnets_bulk(appliance, subnets)
    """
    logger.debug(f"add_local_subnets_bulk: Adding {len(subnets)} subnets")
    
    # Build dictionary-of-dictionaries structure required by API
    subnets_data = {}
    for subnet in subnets:
        # Extract ip_address as the dynamic key
        ip_address = subnet.get('ip_address')
        if not ip_address:
            raise ValueError(f"Subnet config missing 'ip_address': {subnet}")
        
        # Build properties dict (all fields except ip_address)
        props = {k: v for k, v in subnet.items() if k != 'ip_address'}
        subnets_data[ip_address] = props
    
    url = RestURL.SUBNETS3_CONFIGURED_ADDMULTIPLE
    return appliancePostBySp(url, subnets_data, appliance)


def configure_localSubnet(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure localSubnet with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_localSubnet("<redacted-ip>", config)
    """
    logger.info(f"Configuring localSubnet on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_localSubnet is a template - customize for your use case")
    return {}

