"""
Vrf REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: vrf

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_return_routing_segmentation_enable_defined: Return Routing Segmentation enable defined in Orchestrator
    - update_routing_segmentation_enable: Update Routing Segmentation enable
    - delete_specific_segment_dnat_policies: Delete specific segment DNAT policies
    - get_dnat_policies_configured_orchestrator: Get all DNAT Policies configured on the orchestrator or DNAT Policies of required source segment
    - edit_dnat_policies_required_source: Edit DNAT Policies of required source segment
    - get_security_policies_configured_orchestrator: Get all Security Policies configured on the orchestrator
    - edit_orchestration_security_policies: Edit orchestration Security policies
    - get_security_maps: Gets all security maps
    - delete_required_segment: Delete required segment
    - get_returns_required_segment_defined_orchestrator: Returns required or all Segment defined in Orchestrator
    - modify_existing_segment: Modify existing Segment
    - add_new_segment: Add new Segment
    - get_returns_disabled_inter_segment_snat: Returns all disabled Inter-Segment SNAT rules defined in Orchestrator
    - add_edit_inter_segment_snat: Add/Edit Inter-Segment SNAT rules
    - get_nat_policies: Get all D-NAT Policies
    
    VRF Helper Functions (extracted from template):
    - enable_vrf: Enable VRF on the orchestrator
    - disable_vrf: Disable VRF on the orchestrator
    - get_segments: Fetch all existing VRF segments
    - get_segment_id: Get segment ID for a given segment name
    - add_segments: Add VRF segments to the orchestrator
    - delete_segments: Delete VRF segments from the orchestrator
    - get_zone_id_vrf: Get zone ID for a given segment and zone name
    - add_intersegment_dnat: Add Inter-Segment DNAT rule between segments
    - delete_intersegment_dnat: Delete all Inter-Segment DNAT rules for a segment
    - enable_intersegment_snat: Enable Inter-Segment SNAT rule between segments
    - disable_intersegment_snat: Disable Inter-Segment SNAT rule between segments
    - add_security_policy_vrf: Add security policy rule between VRF zones
    
    Helper Functions:
    - configure_vrf: Configure VRF wrapper
    - create_multiple_vrfs: Create multiple VRFs in batch
    
    Note:
    - enable_e2e_zbf moved to gms/zones.py (uses zones endpoint)
    - enable_subnet_sharing_vrf removed (EdgeConnect function, uses appliance SYSTEM endpoint)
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


def get_return_routing_segmentation_enable_defined() -> dict:
    """
    Return Routing Segmentation enable defined in Orchestrator
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving routing segmentation enable status")
    url = GmsRestURL.VRF_ENABLE
    
    return getGmsRestSession(url)


def update_routing_segmentation_enable(
    enable: bool,
) -> dict:
    """
    Update Routing Segmentation enable
    
    Args:
        enable: Routing Segmentation Enable
    
    Returns:
        dict: API response
    """
    logger.info(f"Updating routing segmentation: enabled={enable}")
    url = GmsRestURL.VRF_ENABLE
    
    payload = {
        "enable": enable,
    }
    
    return postGmsRestSession(url, payload)


def delete_specific_segment_dnat_policies(segment_id: str) -> dict:
    """
    Delete specific segment DNAT policies.
    
    Args:
        segment_id: Segment ID/primary key
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting specific segment DNAT policies for segment {segment_id}")
    url = f"{GmsRestURL.VRF_CONFIG_MAPS}?segmentId={segment_id}"
    
    return deleteGmsRestSession(url)


def get_dnat_policies_configured_orchestrator(segment_id: Optional[str] = None) -> dict:
    """
    (1) Get all DNAT Policies configured on the orchestrator (2) Get DNAT Policies of required source segment.
    
    Args:
        segment_id: Optional segment ID. If provided, gets policies for specific segment.
                    If None, gets all DNAT policies.
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving DNAT policies{f' for segment {segment_id}' if segment_id else ' (all)'}")
    url = GmsRestURL.VRF_CONFIG_MAPS
    if segment_id:
        url = f"{url}?segmentId={segment_id}"
    
    return getGmsRestSession(url)


def edit_dnat_policies_required_source(
    data: dict,
) -> dict:
    """
    Edit DNAT Policies of required source segment
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    logger.info("Editing DNAT policies for source segment")
    url = GmsRestURL.VRF_CONFIG_MAPS
    
    
    return postGmsRestSession(url, data)


def get_security_policies_configured_orchestrator() -> dict:
    """
    Get all Security Policies configured on the orchestrator
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving security policies configured on orchestrator")
    url = GmsRestURL.VRF_CONFIG_SECURITY_POLICIES
    
    return getGmsRestSession(url)


def edit_orchestration_security_policies(
    data: Dict[str, Any],
    options: Optional[Dict[str, Any]] = None,
    settings: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Edit orchestration Security policies
    
    Args:
        data: No description
        options: No description
        settings: No description
    
    Returns:
        dict: API response
    """
    logger.info("Editing orchestration security policies")
    url = GmsRestURL.VRF_CONFIG_SECURITY_POLICIES
    
    payload = {
        "data": data,
        "options": options,
        "settings": settings,
    }
    
    return postGmsRestSession(url, payload)


def get_security_maps(ne_pk: str, cached: bool = True) -> dict:
    """
    Gets all security maps for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving all security maps for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.VRF_CONFIG_SECURITYPOLICIESSEGMENTS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def delete_required_segment(segment_id: str) -> dict:
    """
    Delete required segment.
    
    Args:
        segment_id: Segment ID/primary key
    
    Returns:
        dict: API response
    """
    logger.info(f"Deleting segment {segment_id}")
    url = f"{GmsRestURL.VRF_SEGMENTS}?segmentId={segment_id}"
    
    return deleteGmsRestSession(url)


def get_returns_required_segment_defined_orchestrator(segment_id: Optional[str] = None) -> dict:
    """
    Returns required or all Segment defined in Orchestrator.
    
    Args:
        segment_id: Optional segment ID. If provided, gets specific segment.
                    If None, gets all segments.
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving segments{f' (segment {segment_id})' if segment_id else ' (all)'}")
    url = GmsRestURL.VRF_SEGMENTS
    if segment_id:
        url = f"{url}?segmentId={segment_id}"
    
    return getGmsRestSession(url)


def modify_existing_segment(
    name: str,
) -> dict:
    """
    Modify existing Segment
    
    Args:
        name: Segment name
    
    Returns:
        dict: API response
    """
    logger.info(f"Modifying segment '{name}'")
    url = GmsRestURL.VRF_SEGMENTS
    
    payload = {
        "name": name,
    }
    
    return putGmsRestSession(url, payload)


def add_new_segment(
    name: str,
) -> dict:
    """
    Add new Segment
    
    Args:
        name: Segment name
    
    Returns:
        dict: API response
    """
    logger.info(f"Adding new segment '{name}'")
    url = GmsRestURL.VRF_SEGMENTS
    
    payload = {
        "name": name,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_disabled_inter_segment_snat() -> dict:
    """
    Returns all disabled Inter-Segment SNAT rules defined in Orchestrator
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving disabled inter-segment SNAT rules")
    url = GmsRestURL.VRF_CONFIG_SNATMAPS
    
    return getGmsRestSession(url)


def add_edit_inter_segment_snat(
    data: dict,
) -> dict:
    """
    Add/Edit Inter-Segment SNAT rules
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    logger.info("Adding/editing inter-segment SNAT rules")
    url = GmsRestURL.VRF_CONFIG_SNATMAPS
    
    
    return postGmsRestSession(url, data)


def get_nat_policies() -> dict:
    """
    Get all D-NAT Policies
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving all D-NAT policies")
    url = GmsRestURL.VRFSEGMENTS
    
    return getGmsRestSession(url)


# ============================================================================
# VRF HELPER FUNCTIONS - Extracted from template for common VRF operations
# ============================================================================


def enable_vrf(wait_time: int = 90) -> None:
    """
    Enable VRF (Virtual Routing and Forwarding) on the orchestrator.
    
    This function enables VRF and waits for the settings to propagate
    to all appliances managed by the orchestrator.
    
    Args:
        wait_time: Time in seconds to wait for VRF settings to push to appliances (default: 90)
    
    Returns:
        None
    
    Example:
        >>> enable_vrf()
        >>> enable_vrf(wait_time=120)
    """
    import time
    
    logger.info("Enabling VRF")
    vrf_data = {"enable": True}
    postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
    
    logger.info(f"Waiting {wait_time} seconds for VRF settings to propagate to all appliances")
    time.sleep(wait_time)
    logger.info("VRF enabled successfully")


def disable_vrf(wait_time: int = 90) -> None:
    """
    Disable VRF (Virtual Routing and Forwarding) on the orchestrator.
    
    This function disables VRF and waits for the settings to propagate
    to all appliances managed by the orchestrator.
    
    Args:
        wait_time: Time in seconds to wait for VRF settings to push to appliances (default: 90)
    
    Returns:
        None
    
    Example:
        >>> disable_vrf()
        >>> disable_vrf(wait_time=120)
    """
    import time
    
    logger.info("Disabling VRF")
    vrf_data = {"enable": False}
    postGmsRestSession(GmsRestURL.VRF_ENABLE, vrf_data)
    
    logger.info(f"Waiting {wait_time} seconds for VRF settings to propagate to all appliances")
    time.sleep(wait_time)
    logger.info("VRF disabled successfully")


def get_segments(detail: bool = True) -> List:
    """
    Fetch all existing VRF segments from the orchestrator.
    
    Args:
        detail: If True, returns full segment details. If False, returns only segment IDs (default: True)
    
    Returns:
        list: List of segment details (if detail=True) or segment IDs (if detail=False)
    
    Example:
        >>> segments = get_segments(detail=True)
        >>> segment_ids = get_segments(detail=False)
    """
    logger.debug("Fetching existing VRF segments")
    segments = getGmsRestSession(GmsRestURL.VRF_SEGMENTS)
    
    if detail:
        return list(segments.values())
    else:
        return list(segments.keys())


def get_segment_id(segment_name: str = 'Default') -> Optional[str]:
    """
    Get the segment ID for a given segment name.
    
    Args:
        segment_name: Name of the segment to look up (default: 'Default')
    
    Returns:
        str: Segment ID if found, None otherwise
    
    Example:
        >>> segment_id = get_segment_id('Red')
        >>> default_id = get_segment_id()
    """
    logger.debug(f"Looking up segment ID for '{segment_name}'")
    segments = get_segments(detail=True)
    
    for seg in segments:
        if seg['name'] == segment_name:
            logger.debug(f"Found segment ID {seg['id']} for '{segment_name}'")
            return seg['id']
    
    logger.warning(f"Segment '{segment_name}' not found")
    return None


def add_segments(segments: List[str], wait_time: int = 90, auto_enable_vrf: bool = True) -> None:
    """
    Add VRF segments to the orchestrator.
    
    This function adds one or more VRF segments. If VRF is not enabled and auto_enable_vrf
    is True, it will enable VRF first. It will also delete existing segments if more than
    one segment already exists.
    
    Args:
        segments: List of segment names to add
        wait_time: Time in seconds to wait after each segment addition (default: 90)
        auto_enable_vrf: Automatically enable VRF if it's not already enabled (default: True)
    
    Returns:
        None
    
    Example:
        >>> add_segments(['Red', 'Blue', 'Green'])
        >>> add_segments(['Segment1'], wait_time=120)
    """
    import time
    
    logger.info(f"Adding VRF segments: {segments}")
    
    # Check if VRF is enabled
    vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
    if not vrf_enabled.get('enable', False):
        if auto_enable_vrf:
            logger.info("VRF is not enabled, enabling it first")
            enable_vrf(wait_time=wait_time)
        else:
            logger.warning("VRF is not enabled - segments should not be added without enabling VRF")
    
    # Check existing segments
    existing_segments = get_segments(detail=False)
    if len(existing_segments) > 1:
        logger.info(f"Found {len(existing_segments)} existing segments, deleting them first")
        delete_segments(wait_time=wait_time, delete_default=False)
    
    # Add each segment
    for seg in segments:
        segment_data = {"name": seg}
        logger.info(f"Adding segment '{seg}'")
        postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
        logger.info(f"Waiting {wait_time} seconds for VRF settings to propagate")
        time.sleep(wait_time)
    
    logger.info("All VRF segments added successfully")


def delete_segments(segment_id: str = "all", wait_time: int = 90, delete_default: bool = False) -> None:
    """
    Delete VRF segments from the orchestrator.
    
    Args:
        segment_id: Segment ID to delete, or "all" to delete all segments (default: "all")
        wait_time: Time in seconds to wait after deletion (default: 90)
        delete_default: If True, also deletes the default segment (default: False)
    
    Returns:
        None
    
    Example:
        >>> delete_segments()  # Deletes all except default
        >>> delete_segments(segment_id="5", wait_time=120)
        >>> delete_segments(delete_default=True)  # Deletes all including default
    """
    import time
    
    logger.info(f"Deleting VRF segments (segment_id={segment_id}, delete_default={delete_default})")
    
    if segment_id == "all":
        segments = get_segments(detail=False)
        for seg in segments:
            if not delete_default and seg == "0":
                logger.debug("Skipping default segment (ID=0)")
                continue
            
            tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + seg
            logger.info(f"Deleting segment ID: {seg}")
            deleteGmsRestSession(tail_url)
    else:
        tail_url = GmsRestURL.VRF_SEGMENTS + "?id=" + str(segment_id)
        logger.info(f"Deleting segment ID: {segment_id}")
        deleteGmsRestSession(tail_url)
    
    logger.info(f"Waiting {wait_time} seconds for VRF settings to propagate")
    time.sleep(wait_time)
    logger.info("VRF segments deleted successfully")


def get_zone_id_vrf(segment_name: str = "Default", zone_name: str = "Default") -> Optional[str]:
    """
    Get the zone ID for a given segment and zone name.
    
    Args:
        segment_name: Name of the segment (default: "Default")
        zone_name: Name of the zone (default: "Default")
    
    Returns:
        str: Zone ID if found, None otherwise
    
    Example:
        >>> zone_id = get_zone_id_vrf("Red", "TrustZone")
        >>> default_zone_id = get_zone_id_vrf()
    """
    logger.debug(f"Fetching zone ID for segment '{segment_name}', zone '{zone_name}'")
    
    segment_id = get_segment_id(segment=segment_name)
    if segment_id is None:
        logger.error(f"Segment '{segment_name}' not found")
        return None
    
    vrf_zone_map = getGmsRestSession(GmsRestURL.VRF_ZONES_MAP)
    
    for vrf_id, zone_data in list(vrf_zone_map.items()):
        if vrf_id == str(segment_id):
            zones = list(zone_data.values())
            for zone in zones:
                if zone['name'] == zone_name:
                    logger.debug(f"Found zone ID {zone['id']} for segment '{segment_name}', zone '{zone_name}'")
                    return zone['id']
    
    logger.warning(f"Zone '{zone_name}' not found in segment '{segment_name}'")
    return None


def add_intersegment_dnat(src_segment: str, dst_segment: str, dst_ip: str, 
                          trans_dst_ip: str, acl: str = "", 
                          priority: str = "20000", enable: bool = True,
                          wait_time: int = 60) -> None:
    """
    Add Inter-Segment DNAT rule between two VRF segments.
    
    Args:
        src_segment: Source segment name
        dst_segment: Destination segment name
        dst_ip: Destination IP address to match
        trans_dst_ip: Translated destination IP address
        acl: ACL name for matching (default: "")
        priority: Rule priority (default: "20000")
        enable: Enable the rule (default: True)
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> add_intersegment_dnat(
        ...     src_segment="Red",
        ...     dst_segment="Blue",
        ...     dst_ip="<redacted-ip>",
        ...     trans_dst_ip="<redacted-ip>",
        ...     acl="my_acl"
        ... )
    """
    import time
    from api.common.http_exceptions import EnhancedHTTPException
    
    logger.info(f"Adding Inter-Segment DNAT rule from '{src_segment}' to '{dst_segment}'")
    
    src_seg_id = get_segment_id(segment=src_segment)
    dst_seg_id = str(get_segment_id(segment=dst_segment))
    
    if src_seg_id is None or dst_seg_id is None:
        logger.error("Failed to get segment IDs")
        return
    
    dnat_data = {
        priority: {
            "match": {
                "acl": acl,
                "matchstr": {
                    "dst_ip": dst_ip
                }
            },
            "set": {
                "dst_vrf": dst_seg_id,
                "trans_dst_ip": trans_dst_ip
            },
            "comment": "",
            "enable": enable,
            "gms_marked": True,
            "misc": ""
        }
    }
    
    tail_url = GmsRestURL.VRF_DNAT % str(src_seg_id)
    
    try:
        # Try to get existing rules and merge
        dnatrules = getGmsRestSession(tail_url)
        dnatrules.update(dnat_data)
    except EnhancedHTTPException:
        # No existing rules, use new data
        logger.debug("No existing DNAT rules found, creating new")
        dnatrules = dnat_data
    
    postGmsRestSession(tail_url, dnatrules)
    
    logger.info(f"Waiting {wait_time} seconds for DNAT settings to propagate")
    time.sleep(wait_time)
    logger.info(f"Inter-Segment DNAT rule added from '{src_segment}' to '{dst_segment}'")


def delete_intersegment_dnat(segment: str, wait_time: int = 60) -> None:
    """
    Delete all Inter-Segment DNAT rules for a specific segment.
    
    Args:
        segment: Segment name to delete DNAT rules for
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> delete_intersegment_dnat("Red")
        >>> delete_intersegment_dnat("Blue", wait_time=90)
    """
    import time
    
    logger.info(f"Deleting all Inter-Segment DNAT rules for segment '{segment}'")
    
    seg_id = get_segment_id(segment=segment)
    if seg_id is None:
        logger.error(f"Segment '{segment}' not found")
        return
    
    deleteGmsRestSession(GmsRestURL.VRF_DNAT % str(seg_id))
    
    logger.info(f"Waiting {wait_time} seconds for DNAT settings to propagate")
    time.sleep(wait_time)
    logger.info(f"All Inter-Segment DNAT rules deleted for segment '{segment}'")


def enable_intersegment_snat(src_segment: str, dst_segment: str, wait_time: int = 60) -> None:
    """
    Enable Inter-Segment SNAT rule between two VRF segments.
    
    Args:
        src_segment: Source segment name
        dst_segment: Destination segment name
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> enable_intersegment_snat("Red", "Blue")
        >>> enable_intersegment_snat("Segment1", "Segment2", wait_time=90)
    """
    import time
    
    logger.info(f"Enabling Inter-Segment SNAT rule from '{src_segment}' to '{dst_segment}'")
    
    src_seg_id = get_segment_id(segment=src_segment)
    dst_seg_id = get_segment_id(segment=dst_segment)
    
    if src_seg_id is None or dst_seg_id is None:
        logger.error("Failed to get segment IDs")
        return
    
    srctodst = str(src_seg_id) + "_" + str(dst_seg_id)
    snat_data = {
        srctodst: {"enable": True}
    }
    
    postGmsRestSession(GmsRestURL.VRF_SNAT, snat_data)
    
    logger.info(f"Waiting {wait_time} seconds for SNAT settings to propagate")
    time.sleep(wait_time)
    logger.info(f"Inter-Segment SNAT rule enabled from '{src_segment}' to '{dst_segment}'")


def disable_intersegment_snat(src_segment: str, dst_segment: str, wait_time: int = 60) -> None:
    """
    Disable Inter-Segment SNAT rule between two VRF segments.
    
    Args:
        src_segment: Source segment name
        dst_segment: Destination segment name
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> disable_intersegment_snat("Red", "Blue")
        >>> disable_intersegment_snat("Segment1", "Segment2", wait_time=90)
    """
    import time
    
    logger.info(f"Disabling Inter-Segment SNAT rule from '{src_segment}' to '{dst_segment}'")
    
    src_seg_id = get_segment_id(segment=src_segment)
    dst_seg_id = get_segment_id(segment=dst_segment)
    
    if src_seg_id is None or dst_seg_id is None:
        logger.error("Failed to get segment IDs")
        return
    
    srctodst = str(src_seg_id) + "_" + str(dst_seg_id)
    snat_data = {
        srctodst: {"enable": False}
    }
    
    postGmsRestSession(GmsRestURL.VRF_SNAT, snat_data)
    
    logger.info(f"Waiting {wait_time} seconds for SNAT settings to propagate")
    time.sleep(wait_time)
    logger.info(f"Inter-Segment SNAT rule disabled from '{src_segment}' to '{dst_segment}'")


def add_security_policy_vrf(src_zone: str = "Default", dst_zone: str = "Default",
                            src_segment: str = "Default", dst_segment: str = "Default",
                            action: str = "allow", acl: str = "",
                            priority: str = '20000', logging: str = "disable",
                            logging_priority: str = "0", rule: str = 'enable',
                            wait_time: int = 60) -> None:
    """
    Add security policy rule between VRF zones.
    
    Args:
        src_zone: Source zone name (default: "Default")
        dst_zone: Destination zone name (default: "Default")
        src_segment: Source segment/VRF name (default: "Default")
        dst_segment: Destination segment/VRF name (default: "Default")
        action: Policy action - "allow" or "deny" (default: "allow")
        acl: ACL name for matching (default: "")
        priority: Rule priority (default: '20000')
        logging: Logging setting - "enable" or "disable" (default: "disable")
        logging_priority: Logging priority (default: "0")
        rule: Rule state - "enable" or "disable" (default: 'enable')
        wait_time: Time in seconds to wait for settings to propagate (default: 60)
    
    Returns:
        None
    
    Example:
        >>> add_security_policy_vrf(
        ...     src_zone="TrustZone",
        ...     dst_zone="UntrustZone",
        ...     src_segment="Red",
        ...     dst_segment="Blue",
        ...     action="allow",
        ...     acl="my_acl"
        ... )
    """
    import time
    
    logger.info(f"Adding security policy rule from VRF '{src_segment}' zone '{src_zone}' "
                f"to VRF '{dst_segment}' zone '{dst_zone}'")
    
    src_zone_id = get_zone_id_vrf(segment_name=src_segment, zone_name=src_zone)
    dst_zone_id = get_zone_id_vrf(segment_name=dst_segment, zone_name=dst_zone)
    
    if src_zone_id is None or dst_zone_id is None:
        logger.error("Failed to get zone IDs")
        return
    
    from_to = str(src_zone_id) + "_" + str(dst_zone_id)
    
    policy_data = {
        "data": {
            "map1": {
                from_to: {
                    "prio": {
                        priority: {
                            "match": {'acl': acl},
                            "misc": {
                                'rule': rule,
                                'logging': logging,
                                'logging_priority': logging_priority
                            },
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': action}
                        },
                        "65535": {
                            "match": {},
                            "misc": {
                                'rule': 'enable',
                                'logging': 'disable',
                                'logging_priority': 0
                            },
                            "comment": "",
                            "gms_marked": True,
                            "set": {'action': 'deny'}
                        }
                    }
                }
            }
        },
        "settings": {
            "map1": {
                "logging": {
                    "imp_fw_drop": "2"
                }
            }
        },
        "options": {
            "merge": False,
            "templateApply": False
        }
    }
    
    src_seg_id = get_segment_id(segment=src_segment)
    dst_seg_id = get_segment_id(segment=dst_segment)
    
    if src_seg_id is None or dst_seg_id is None:
        logger.error("Failed to get segment IDs")
        return
    
    map_name = str(src_seg_id) + "_" + str(dst_seg_id)
    tail_url = GmsRestURL.VRF_SECURITY_POLICY_MAP % map_name
    
    postGmsRestSession(tail_url, policy_data)
    
    logger.info(f"Waiting {wait_time} seconds for security policy settings to propagate")
    time.sleep(wait_time)
    logger.info(f"Security policy rule added from VRF '{src_segment}' zone '{src_zone}' "
                f"to VRF '{dst_segment}' zone '{dst_zone}'")


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_vrf(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure vrf with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_vrf(config, gms)
    """
    logger.info(f"Configuring vrf: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_vrf is a template - customize for your use case")
    return {}


def create_multiple_vrfs(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple vrfs.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_vrfs(configs, gms)
    """
    logger.info(f"Creating {len(configs)} vrf(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_vrf(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create vrf: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} vrf(s)")
    return results

