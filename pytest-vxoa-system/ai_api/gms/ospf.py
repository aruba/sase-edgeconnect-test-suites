"""
Ospf REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: ospf

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    # Base API Functions (Auto-generated)
    - get_segments_ospf_interfaces_configurations: Get all segments OSPF Interfaces configurations.
    - get_segments_system_level_ospf: Get all segments system level OSPF configuration.
    - get_appliance_ospf_areas: Get appliance's OSPF areas configuration data.
    - get_ospf_interfaces: Get OSPF interfaces configuration data.
    - get_appliance_ospf_system_level: Get appliance's OSPF system level configuration data.
    - get_segments_ospf_interfaces_state: Gets all segments OSPF interfaces state.
    - get_segments_ospf_neighbors_state: Gets all segments OSPF neighbors state.
    - get_segments_ospf_state: Gets all segments OSPF state.
    - get_state_ospf_interfaces: Gets the state of the OSPF interfaces.
    - get_state_ospf_neighbors: Gets the state of the OSPF neighbors.
    - get_state_ospf: Gets the state of the OSPF.
    
    # OSPF Configuration Helper Functions (Extracted from templates)
    - configure_ospf_system: Enable and configure OSPF at system level.
    - disable_ospf_system: Disable OSPF at system level.
    - add_ospf_area: Add an OSPF area configuration.
    - delete_ospf_areas: Delete OSPF areas.
    - add_ospf_interface: Add or configure an OSPF interface.
    - delete_ospf_interfaces: Delete OSPF interfaces.
    - get_ospf_neighbors_state: Get OSPF neighbor states.
    - verify_ospf_neighbors_full: Verify neighbors reach Full state.
    - get_ospf_routes: Get OSPF-learned routes from routing table.
    - verify_ospf_routes: Verify expected OSPF routes are present.
    - verify_ospf_redistribution: Verify OSPF routes redistribution between appliances.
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


def get_segments_ospf_interfaces_configurations(
) -> dict:
    """
    Get all segments OSPF Interfaces configurations.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OSPF_CONFIG_ALLVRFS_INTERFACES
    
    return getGmsRestSession(url)


def get_segments_system_level_ospf(
) -> dict:
    """
    Get all segments system level OSPF configuration.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OSPF_CONFIG_ALLVRFS_SYSTEM
    
    return getGmsRestSession(url)


def get_appliance_ospf_areas(ne_pk: str, cached: bool = True) -> dict:
    """
    Get appliance's OSPF areas configuration data.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF areas for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_CONFIG_AREAS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_ospf_interfaces(ne_pk: str, cached: bool = True) -> dict:
    """
    Get OSPF interfaces configuration data for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF interfaces for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_CONFIG_INTERFACES}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_appliance_ospf_system_level(ne_pk: str, cached: bool = True) -> dict:
    """
    Get appliance's OSPF system level configuration data.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF system level config for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_CONFIG_SYSTEM}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_segments_ospf_interfaces_state(
) -> dict:
    """
    Gets all segments OSPF interfaces state.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OSPF_STATE_ALLVRFS_INTERFACES
    
    return getGmsRestSession(url)


def get_segments_ospf_neighbors_state(
) -> dict:
    """
    Gets all segments OSPF neighbors state.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OSPF_STATE_ALLVRFS_NEIGHBORS
    
    return getGmsRestSession(url)


def get_segments_ospf_state(
) -> dict:
    """
    Gets all segments OSPF state.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.OSPF_STATE_ALLVRFS_SYSTEM
    
    return getGmsRestSession(url)


def get_state_ospf_interfaces(ne_pk: str, cached: bool = True) -> dict:
    """
    Gets the state of the OSPF interfaces for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF interface state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_STATE_INTERFACES}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_state_ospf_neighbors(ne_pk: str, cached: bool = True) -> dict:
    """
    Gets the state of the OSPF neighbors for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF neighbor state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_STATE_NEIGHBORS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_state_ospf(ne_pk: str, cached: bool = True) -> dict:
    """
    Gets the state of the OSPF for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving OSPF state for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.OSPF_STATE_SYSTEM}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# OSPF Configuration Helper Functions
# ============================================================================

def configure_ospf_system(
    ne_pk: str,
    segment_id: str,
    router_id: str,
    enable: bool = True,
    redist_map: str = "default_rtmap_to_ospf",
    opaque_enable: bool = True
) -> dict:
    """
    Configure OSPF at system level on an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        router_id: OSPF router ID (e.g., '<redacted-ip>')
        enable: Enable OSPF (default: True)
        redist_map: Route redistribution map name (default: 'default_rtmap_to_ospf')
        opaque_enable: Enable OSPF opaque LSA support (default: True)
    
    Returns:
        dict: API response
        
    Example:
        >>> configure_ospf_system('1.NE', '0', '<redacted-ip>')
        >>> configure_ospf_system('1.NE', '1', '<redacted-ip>', redist_map='custom_rtmap')
    """
    logger.info(f"Configuring OSPF on appliance {ne_pk} segment {segment_id} with router ID {router_id}")
    
    rest_data = {
        "redistMapToOSPF": redist_map,
        "enable": enable,
        "routerId": router_id,
        "opaque_enable": opaque_enable
    }
    
    url = GmsRestURL.OSPF_CONFIG_VRF % (ne_pk, segment_id)
    
    return postGmsRestSession(url, rest_data)


def disable_ospf_system(
    ne_pk: str,
    segment_id: str,
    delete_areas: bool = True,
    delete_interfaces: bool = True
) -> dict:
    """
    Disable OSPF at system level on an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        delete_areas: Delete all OSPF areas before disabling (default: True)
        delete_interfaces: Delete all OSPF interfaces before disabling (default: True)
    
    Returns:
        dict: API response
        
    Example:
        >>> disable_ospf_system('1.NE', '0')
        >>> disable_ospf_system('1.NE', '1', delete_areas=False)
    """
    logger.info(f"Disabling OSPF on appliance {ne_pk} segment {segment_id}")
    
    # Clean up interfaces and areas first if requested
    if delete_interfaces:
        delete_ospf_interfaces(ne_pk, segment_id)
    if delete_areas:
        delete_ospf_areas(ne_pk, segment_id)
    
    # Get current config and disable OSPF
    url_base = GmsRestURL.OSPF_CONFIG_VRF % (ne_pk, segment_id)
    rest_data = getGmsRestSession(url_base)
    
    rest_data['enable'] = False
    if 'routerId' not in rest_data:
        rest_data['routerId'] = ('0.0.0.0')
    
    return postGmsRestSession(url_base, rest_data)


def add_ospf_area(
    ne_pk: str,
    segment_id: str,
    area: str = ("0.0.0.0"),
    area_type: int = 0,
    redist: bool = True,
    summary: bool = True,
    translator_role: int = 0
) -> dict:
    """
    Add an OSPF area to an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        area: OSPF area ID (default: '0.0.0.0')
        area_type: Area type - 0=Normal, 1=Stub, 2=NSSA (default: 0)
        redist: Allow redistribution from this area (default: True)
        summary: Allow summary LSAs in this area (default: True)
        translator_role: NSSA translator role - 0=Candidate, 1=Never, 2=Always (default: 0)
    
    Returns:
        dict: API response
        
    Example:
        >>> add_ospf_area('1.NE', '0', area='0.0.0.0')
        >>> add_ospf_area('1.NE', '0', area='<redacted-ip>', area_type=2)
    """
    logger.info(f"Adding OSPF area {area} on appliance {ne_pk} segment {segment_id}")
    
    # Get current areas configuration
    url = f"{GmsRestURL.OSPF_CONFIG_AREAS}?nePk={ne_pk}&cached=false"
    rest_data = getGmsRestSession(url)
    
    # Add new area
    if segment_id not in rest_data:
        rest_data[segment_id] = {}
    
    rest_data[segment_id][area] = {
        "area_type": area_type,
        "redist": redist,
        "summary": summary,
        "translator_role": translator_role
    }
    
    # Note: This may need to use vxoaChannel endpoint for POST
    # Using direct endpoint as seen in templates
    url_post = f"vxoaChannel/{ne_pk}/rest/json/ospf/config/vrfs/{segment_id}/areas"
    
    return postGmsRestSession(url_post, rest_data)


def delete_ospf_areas(
    ne_pk: str,
    segment_id: str,
    areas: Optional[List[str]] = None
) -> dict:
    """
    Delete OSPF areas from an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        areas: List of area IDs to delete. If None, deletes all areas (default: None)
    
    Returns:
        dict: API response
        
    Example:
        >>> delete_ospf_areas('1.NE', '0')  # Delete all
        >>> delete_ospf_areas('1.NE', '0', areas=['<redacted-ip>', '<redacted-ip>'])
    """
    logger.info(f"Deleting OSPF areas on appliance {ne_pk} segment {segment_id}")
    
    # Get current areas configuration
    url = f"{GmsRestURL.OSPF_CONFIG_AREAS}?nePk={ne_pk}&cached=false"
    rest_data = getGmsRestSession(url)
    
    if segment_id not in rest_data or not rest_data[segment_id]:
        logger.info(f"No OSPF areas present on segment {segment_id}")
        return rest_data
    
    # Delete specified areas or all
    if areas:
        logger.debug(f"Deleting specific areas: {areas}")
        for area in areas:
            rest_data[segment_id].pop(area, None)
    else:
        logger.debug("Deleting all areas")
        rest_data[segment_id] = {}
    
    url_post = f"vxoaChannel/{ne_pk}/rest/json/ospf/config/vrfs/{segment_id}/areas"
    
    return postGmsRestSession(url_post, rest_data)


def add_ospf_interface(
    ne_pk: str,
    segment_id: str,
    interface: str,
    area: str = ("0.0.0.0"),
    cost: int = 1,
    priority: int = 1,
    hello_interval: int = 10,
    dead_interval: int = 40,
    retransmit_interval: int = 4,
    transmit_delay: int = 1,
    auth_type: str = "None",
    auth_key: str = "",
    md5_key: int = 0,
    md5_password: str = "",
    admin_status: bool = True,
    comment: str = ""
) -> dict:
    """
    Add or configure an OSPF interface on an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        interface: Interface name (e.g., 'lan0', 'lan0.100')
        area: OSPF area ID (default: '0.0.0.0')
        cost: OSPF interface cost (default: 1)
        priority: Router priority for DR election (default: 1)
        hello_interval: Hello interval in seconds (default: 10)
        dead_interval: Dead interval in seconds (default: 40)
        retransmit_interval: LSA retransmit interval in seconds (default: 4)
        transmit_delay: LSA transmit delay in seconds (default: 1)
        auth_type: Authentication type - 'None', 'Simple', 'MD5' (default: 'None')
        auth_key: Simple authentication key (default: '')
        md5_key: MD5 key ID (default: 0)
        md5_password: MD5 authentication password (default: '')
        admin_status: Enable interface (default: True)
        comment: Interface comment (default: '')
    
    Returns:
        dict: API response
        
    Example:
        >>> add_ospf_interface('1.NE', '0', 'lan0', area='0.0.0.0')
        >>> add_ospf_interface('1.NE', '0', 'lan1', hello_interval=30, dead_interval=120)
    """
    logger.info(f"Adding OSPF interface {interface} on appliance {ne_pk} segment {segment_id}")
    
    interface_data = {
        "cost": cost,
        "area": area,
        "authKey": auth_key,
        "md5Password": md5_password,
        "authType": auth_type,
        "comment": comment,
        "priority": priority,
        "transmitDelay": transmit_delay,
        "retransmitInterval": retransmit_interval,
        "helloInterval": hello_interval,
        "deadInterval": dead_interval,
        "md5Key": md5_key,
        "adminStatus": admin_status
    }
    
    # Get current interfaces configuration
    url = f"{GmsRestURL.OSPF_CONFIG_INTERFACES}?nePk={ne_pk}&cached=false"
    rest_data = getGmsRestSession(url)
    
    # Add/update interface
    rest_data[interface] = interface_data
    
    url_post = f"vxoaChannel/{ne_pk}/rest/json/ospf/config/vrfs/{segment_id}/interfaces"
    
    return postGmsRestSession(url_post, rest_data)


def delete_ospf_interfaces(
    ne_pk: str,
    segment_id: str,
    interfaces: Optional[List[str]] = None
) -> dict:
    """
    Delete OSPF interfaces from an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        interfaces: List of interface names to delete. If None, deletes all (default: None)
    
    Returns:
        dict: API response
        
    Example:
        >>> delete_ospf_interfaces('1.NE', '0')  # Delete all
        >>> delete_ospf_interfaces('1.NE', '0', interfaces=['lan0', 'lan1'])
    """
    logger.info(f"Deleting OSPF interfaces on appliance {ne_pk} segment {segment_id}")
    
    # Get current interfaces configuration
    url = f"{GmsRestURL.OSPF_CONFIG_INTERFACES}?nePk={ne_pk}&cached=false"
    rest_data = getGmsRestSession(url)
    
    if not rest_data:
        logger.info(f"No OSPF interfaces present on segment {segment_id}")
        return rest_data
    
    # Delete specified interfaces or all
    if interfaces:
        logger.debug(f"Deleting specific interfaces: {interfaces}")
        for interface in interfaces:
            rest_data.pop(interface, None)
    else:
        logger.debug("Deleting all OSPF interfaces")
        rest_data = {}
    
    url_post = f"vxoaChannel/{ne_pk}/rest/json/ospf/config/vrfs/{segment_id}/interfaces"
    
    return postGmsRestSession(url_post, rest_data)


def get_ospf_neighbors_state(
    ne_pk: str,
    segment_id: str,
    neighbor_ips: Optional[List[str]] = None,
    cached: bool = False
) -> List[str]:
    """
    Get OSPF neighbor states for an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        neighbor_ips: List of neighbor IPs to check. If None, returns all (default: None)
        cached: Get data from cache (True) or from appliance (False). Defaults to False
    
    Returns:
        List[str]: List of neighbor states (e.g., ['Full', 'Full', 'Init'])
        
    Example:
        >>> get_ospf_neighbors_state('1.NE', '0')
        ['Full', 'Full']
        >>> get_ospf_neighbors_state('1.NE', '0', neighbor_ips=['<redacted-ip>'])
        ['Full']
    """
    logger.debug(f"Getting OSPF neighbor states for appliance {ne_pk} segment {segment_id}")
    
    # Get neighbor state data
    url = f"vxoaChannel/{ne_pk}/rest/json/ospf/state/vrfs/{segment_id}/neighbors?cached={str(cached).lower()}"
    rest_data = getGmsRestSession(url)
    
    neighbors_state = []
    if rest_data and 'neighborState' in rest_data:
        if neighbor_ips:
            logger.debug(f"Filtering neighbors: {neighbor_ips}")
            neighbors = [x for x in rest_data['neighborState'] if x['ip_addr'] in neighbor_ips]
        else:
            neighbors = rest_data['neighborState']
        
        neighbors_state = [x['neighbor_state'] for x in neighbors]
    
    logger.debug(f"Found neighbor states: {neighbors_state}")
    return neighbors_state


def verify_ospf_neighbors_full(
    ne_pk: str,
    segment_id: str,
    neighbor_ips: List[str],
    timeout: int = 180,
    check_interval: int = 10
) -> bool:
    """
    Verify that OSPF neighbors reach 'Full' state within timeout.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        neighbor_ips: List of neighbor IP addresses to verify
        timeout: Maximum time to wait in seconds (default: 180)
        check_interval: Time between checks in seconds (default: 10)
    
    Returns:
        bool: True if all neighbors reach Full state, False otherwise
        
    Example:
        >>> verify_ospf_neighbors_full('1.NE', '0', ['<redacted-ip>', '<redacted-ip>'])
        True
    """
    import time
    
    logger.info(f"Verifying OSPF neighbors {neighbor_ips} reach Full state on appliance {ne_pk}")
    
    neighbors_cnt = len(neighbor_ips)
    expected_states = ['Full'] * neighbors_cnt
    elapsed = 0
    
    while elapsed <= timeout:
        actual_states = get_ospf_neighbors_state(ne_pk, segment_id, neighbor_ips)
        
        if expected_states == actual_states:
            logger.info(f"All OSPF neighbors reached Full state after {elapsed}s")
            return True
        
        logger.debug(f"Current states: {actual_states}, waiting... ({elapsed}/{timeout}s)")
        time.sleep(check_interval)
        elapsed += check_interval
    
    logger.warning(f"OSPF neighbors did not reach Full state within {timeout}s. Final states: {actual_states}")
    return False


def get_ospf_routes(
    ne_pk: str,
    segment_id: str,
    full_details: bool = False,
    cached: bool = False
) -> List[Any]:
    """
    Get OSPF-learned routes from an appliance segment.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        full_details: Return full route details or just prefixes (default: False)
        cached: Get data from cache (True) or from appliance (False). Defaults to False
    
    Returns:
        List: List of route prefixes (strings) or route detail dicts if full_details=True
        
    Example:
        >>> get_ospf_routes('1.NE', '0')
        ['<redacted-ip>/24', '<redacted-ip>/24']
        >>> get_ospf_routes('1.NE', '0', full_details=True)
        [{'subnet': '<redacted-ip>/24', 'next_hop': '<redacted-ip>', ...}]
    """
    logger.debug(f"Getting OSPF routes for appliance {ne_pk} segment {segment_id}")
    
    # Get routing table data
    url = f"vxoaChannel/{ne_pk}/rest/json/vrfs/{segment_id}/subnets3/all?cached={str(cached).lower()}"
    rest_data = getGmsRestSession(url)
    
    # Filter OSPF-learned routes
    ospf_entries = []
    if rest_data and 'subnets' in rest_data and 'entries' in rest_data['subnets']:
        ospf_entries = [x['state'] for x in rest_data['subnets']['entries'] 
                       if x.get('state', {}).get('learned_ospf', False)]
    
    routes = []
    if full_details:
        details_list = ['subnet', 'next_hop', 'interface', 'state', 'metric', 'admin_distance', 'tag']
        for data in ospf_entries:
            route_details = [
                data.get('prefix'),
                data.get('nextHop'),
                data.get('ifName'),
                data.get('state'),
                data.get('metric'),
                data.get('adminDistance'),
                data.get('routeTag')
            ]
            routes.append(dict(zip(details_list, route_details)))
    else:
        routes = [data.get('prefix') for data in ospf_entries]
    
    logger.debug(f"Found {len(routes)} OSPF routes")
    return routes


def verify_ospf_routes(
    ne_pk: str,
    segment_id: str,
    expected_routes: List[str],
    timeout: int = 180,
    check_interval: int = 20
) -> bool:
    """
    Verify that expected OSPF routes are present on an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        expected_routes: List of route prefixes to verify (e.g., ['<redacted-ip>/24'])
        timeout: Maximum time to wait in seconds (default: 180)
        check_interval: Time between checks in seconds (default: 20)
    
    Returns:
        bool: True if all expected routes are found, False otherwise
        
    Example:
        >>> verify_ospf_routes('1.NE', '0', ['<redacted-ip>/24', '<redacted-ip>/24'])
        True
    """
    import time
    
    logger.info(f"Verifying OSPF routes on appliance {ne_pk} segment {segment_id}")
    logger.debug(f"Expected routes: {expected_routes}")
    
    elapsed = 0
    
    while elapsed <= timeout:
        actual_routes = get_ospf_routes(ne_pk, segment_id, full_details=False)
        
        missing_routes = [route for route in expected_routes if route not in actual_routes]
        
        if not missing_routes:
            logger.info(f"All expected OSPF routes found after {elapsed}s")
            return True
        
        logger.debug(f"Missing routes: {missing_routes}, waiting... ({elapsed}/{timeout}s)")
        time.sleep(check_interval)
        elapsed += check_interval
    
    logger.warning(f"Expected OSPF routes not found within {timeout}s. Missing: {missing_routes}")
    return False


def verify_ospf_redistribution(
    sender_ne_pk: str,
    receiver_ne_pk: str,
    segment_id: str,
    timeout: int = 180,
    check_interval: int = 20
) -> bool:
    """
    Verify OSPF routes are redistributed from one appliance to another via SD-WAN.
    
    Args:
        sender_ne_pk: Source appliance primary key (e.g., '1.NE')
        receiver_ne_pk: Destination appliance primary key (e.g., '2.NE')
        segment_id: Segment/VRF identifier (e.g., '0' for Default)
        timeout: Maximum time to wait in seconds (default: 180)
        check_interval: Time between checks in seconds (default: 20)
    
    Returns:
        bool: True if all sender OSPF routes appear on receiver, False otherwise
        
    Example:
        >>> verify_ospf_redistribution('1.NE', '2.NE', '0')
        True
    """
    import time
    
    logger.info(f"Verifying OSPF redistribution from {sender_ne_pk} to {receiver_ne_pk} on segment {segment_id}")
    
    elapsed = 0
    
    while elapsed <= timeout:
        # Get OSPF routes from both appliances
        sender_routes = sorted(list(set(get_ospf_routes(sender_ne_pk, segment_id))))
        receiver_routes = sorted(list(set(get_ospf_routes(receiver_ne_pk, segment_id))))
        
        logger.debug(f"Sender routes: {sender_routes}")
        logger.debug(f"Receiver routes: {receiver_routes}")
        
        # Check if all sender routes are present on receiver
        missing_routes = [route for route in sender_routes if route not in receiver_routes]
        
        if not missing_routes:
            logger.info(f"All OSPF routes redistributed successfully after {elapsed}s")
            return True
        
        logger.debug(f"Missing routes on receiver: {missing_routes}, waiting... ({elapsed}/{timeout}s)")
        time.sleep(check_interval)
        elapsed += check_interval
    
    logger.warning(f"OSPF redistribution incomplete within {timeout}s. Missing routes: {missing_routes}")
    return False


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def get_ospf_full_config(ne_pk: str, cached: bool = True) -> Dict[str, Any]:
    """
    Get complete OSPF configuration for appliance (system level + areas + interfaces).
    
    Args:
        ne_pk: Appliance ID
        cached: Get data from cache. Defaults to True
    
    Returns:
        dict: Complete OSPF configuration including system, areas, interfaces
        
    Example:
        >>> config = get_ospf_full_config("gms-1")
        >>> print(f"Router ID: {config['system'].get('routerId')}")
    """
    logger.debug(f"get_ospf_full_config: {ne_pk}")
    
    try:
        system = get_appliance_ospf_system_level(ne_pk, cached=cached)
        areas = get_appliance_ospf_areas(ne_pk, cached=cached)
        interfaces = get_ospf_interfaces(ne_pk, cached=cached)
        
        return {
            'system': system,
            'areas': areas,
            'interfaces': interfaces,
            'ne_pk': ne_pk
        }
    except Exception as e:
        logger.warning(f"Failed to get OSPF full config: {e}")
        return {}


def ospf_enabled_on_appliance(ne_pk: str, cached: bool = True) -> bool:
    """
    Check if OSPF is enabled on specific appliance.
    
    Args:
        ne_pk: Appliance ID
        cached: Get data from cache. Defaults to True
    
    Returns:
        bool: True if OSPF enabled, False otherwise
        
    Example:
        >>> if ospf_enabled_on_appliance("gms-1"):
        ...     print("OSPF is enabled")
    """
    logger.debug(f"ospf_enabled_on_appliance: {ne_pk}")
    
    try:
        config = get_appliance_ospf_system_level(ne_pk, cached=cached)
        return config.get('enable', False) or config.get('enabled', False)
    except Exception as e:
        logger.warning(f"Failed to check OSPF status: {e}")
        return False


def get_ospf_neighbors_summary(ne_pk: str) -> Dict[str, Any]:
    """
    Get summary of OSPF neighbors for appliance.
    
    Args:
        ne_pk: Appliance ID
    
    Returns:
        dict: Summary including neighbor count and states
        
    Example:
        >>> summary = get_ospf_neighbors_summary("gms-1")
        >>> print(f"Total neighbors: {summary['total_count']}")
        >>> print(f"Full neighbors: {summary['full_count']}")
    """
    logger.debug(f"get_ospf_neighbors_summary: {ne_pk}")
    
    try:
        neighbors = get_state_ospf_neighbors(ne_pk, cached=False)
        neighbor_list = neighbors if isinstance(neighbors, list) else neighbors.get('neighbors', [])
        
        full_count = sum(1 for n in neighbor_list if n.get('state', '').lower() == 'full')
        
        return {
            'total_count': len(neighbor_list),
            'full_count': full_count,
            'neighbors': neighbor_list,
            'ne_pk': ne_pk
        }
    except Exception as e:
        logger.error(f"Failed to get OSPF neighbors summary: {e}")
        return {
            'total_count': 0,
            'full_count': 0,
            'neighbors': [],
            'ne_pk': ne_pk
        }


def wait_for_ospf_neighbors_full(
    ne_pk: str,
    expected_count: Optional[int] = None,
    timeout: int = 300,
    poll_interval: int = 5
) -> bool:
    """
    Wait for OSPF neighbors to reach FULL state.
    
    Args:
        ne_pk: Appliance ID
        expected_count: Expected number of FULL neighbors. If None, waits for any FULL neighbor
        timeout: Maximum wait time in seconds. Defaults to 300
        poll_interval: Polling interval in seconds. Defaults to 5
    
    Returns:
        bool: True if condition met, False if timeout
        
    Example:
        >>> if wait_for_ospf_neighbors_full("gms-1", expected_count=2, timeout=120):
        ...     print("OSPF neighbors are FULL")
    """
    logger.debug(f"wait_for_ospf_neighbors_full: {ne_pk}, expected={expected_count}")
    
    import time
    elapsed = 0
    
    while elapsed < timeout:
        try:
            summary = get_ospf_neighbors_summary(ne_pk)
            full_count = summary['full_count']
            
            if expected_count is None and full_count > 0:
                logger.info(f"OSPF neighbor(s) FULL on {ne_pk}")
                return True
            elif expected_count is not None and full_count >= expected_count:
                logger.info(f"{full_count} OSPF neighbors FULL on {ne_pk}")
                return True
            
            time.sleep(poll_interval)
            elapsed += poll_interval
        except Exception as e:
            logger.warning(f"Error checking OSPF neighbors: {e}")
            time.sleep(poll_interval)
            elapsed += poll_interval
    
    logger.warning(f"Timeout waiting for OSPF neighbors on {ne_pk}")
    return False


def get_ospf_routes_summary(ne_pk: str, route_type: Optional[str] = None) -> Dict[str, Any]:
    """
    Get summary of OSPF routes for appliance.
    
    Args:
        ne_pk: Appliance ID
        route_type: Filter by route type (e.g., "inter-area", "external"). None for all routes
    
    Returns:
        dict: Summary of OSPF routes including counts by type
        
    Example:
        >>> summary = get_ospf_routes_summary("gms-1")
        >>> print(f"Total OSPF routes: {summary['total_count']}")
        >>> print(f"Inter-area routes: {summary['route_types'].get('inter-area', 0)}")
    """
    logger.debug(f"get_ospf_routes_summary: {ne_pk}")
    
    try:
        routes = get_ospf_routes(ne_pk)
        route_list = routes if isinstance(routes, list) else routes.get('routes', [])
        
        if route_type:
            route_list = [r for r in route_list if r.get('type') == route_type]
        
        # Count by type
        route_types = {}
        for route in route_list:
            rtype = route.get('type', 'unknown')
            route_types[rtype] = route_types.get(rtype, 0) + 1
        
        return {
            'total_count': len(route_list),
            'route_types': route_types,
            'routes': route_list,
            'ne_pk': ne_pk
        }
    except Exception as e:
        logger.error(f"Failed to get OSPF routes summary: {e}")
        return {
            'total_count': 0,
            'route_types': {},
            'routes': [],
            'ne_pk': ne_pk
        }

