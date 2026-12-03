"""
Vrf REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: vrfs

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_return_routing_segmentation_enable: Return Routing Segmentation enable
    - update_routing_segmentation_enable: Update Routing Segmentation enable
    - get_nat_policies: Get all D-NAT Policies
    - edit_nat_policies: Edit D-NAT Policies
    - delete_multiple_vrf_maps: Delete multiple rules from multiple maps
    - delete_specific_segment_nat_policies: Delete specific segment D-NAT policies
    - get_nat_policies_required_source: Get D-NAT Policies of required source segment
    - edit_nat_policies_required_source: Edit D-NAT Policies of required source segment
    - delete_nat_policies_required_rule: Delete D-NAT Policies of required rule
    - get_nat_policies_required_rule: Get D-NAT Policies of required rule
    - edit_nat_policies_required_rule: Edit D-NAT Policies of required rule
    - get_return_segments: Return all Segments
    - add_new_segment: Add new Segment
    - delete_required_segment: Delete required segment
    - get_return_required_segment: Return required Segment
    - modify_existing_segment: Modify existing Segment
    - get_returns_inter_segment_nat_rules: Returns Inter-Segment S-NAT rules
    - add_edit_inter_segment_nat: Add/Edit Inter-Segment S-NAT rules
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


def get_return_routing_segmentation_enable(
    appliance: dict,
) -> dict:
    """
    Return Routing Segmentation enable
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_return_routing_segmentation_enable(appliance)
    """
    logger.debug(f"get_return_routing_segmentation_enable(appliance={appliance})")
    
    url = RestURL.VRF_CONFIG_ENABLE
    
    return applianceGetBySp(url, appliance)


def update_routing_segmentation_enable(
    appliance: dict,
    enable: bool,
) -> dict:
    """
    Update Routing Segmentation enable
    
    Args:
        appliance: Appliance dict object with session
        enable: Routing Segmentation Enable
    
    Returns:
        dict: API response
    
    Example:
        >>> update_routing_segmentation_enable(appliance, enable=True)
    """
    logger.debug(f"update_routing_segmentation_enable(appliance={appliance})")
    
    url = RestURL.VRF_CONFIG_ENABLE
    
    payload = {
        "enable": enable,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_nat_policies(
    appliance: dict,
) -> dict:
    """
    Get all D-NAT Policies
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_policies(appliance)
    """
    logger.debug(f"get_nat_policies(appliance={appliance})")
    
    url = RestURL.VRF_DNAT_MAP
    
    return applianceGetBySp(url, appliance)


def edit_nat_policies(
    appliance: dict,
    data: Dict[str, Any],
    options: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Edit D-NAT Policies
    
    Args:
        appliance: Appliance dict object with session
        data: No description
        options: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> edit_nat_policies(appliance, data={...})
    """
    logger.debug(f"edit_nat_policies(appliance={appliance})")
    
    url = RestURL.VRF_DNAT_MAP
    
    payload = {
        "data": data,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_multiple_vrf_maps(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Delete multiple rules from multiple maps
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_multiple_vrf_maps(appliance)
    """
    logger.debug(f"delete_multiple_vrf_maps(appliance={appliance})")
    
    url = RestURL.VRF_CONFIG_MAPS_DELETE_MULTIPLE
    
    
    return appliancePostBySp(url, data, appliance)


def delete_specific_segment_nat_policies(
    appliance: dict,
    src_vrf: str,
) -> dict:
    """
    Delete specific segment D-NAT policies
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_specific_segment_nat_policies(appliance, src_vrf="value")
    """
    logger.debug(f"delete_specific_segment_nat_policies(appliance={appliance}, src_vrf={src_vrf})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF % (src_vrf)
    
    return applianceRestDeleteBySp(url, appliance)


def get_nat_policies_required_source(
    appliance: dict,
    src_vrf: str,
) -> dict:
    """
    Get D-NAT Policies of required source segment
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_policies_required_source(appliance, src_vrf="value")
    """
    logger.debug(f"get_nat_policies_required_source(appliance={appliance}, src_vrf={src_vrf})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF % (src_vrf)
    
    return applianceGetBySp(url, appliance)


def edit_nat_policies_required_source(
    appliance: dict,
    src_vrf: str,
    data: dict,
) -> dict:
    """
    Edit D-NAT Policies of required source segment
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> edit_nat_policies_required_source(appliance, src_vrf="value")
    """
    logger.debug(f"edit_nat_policies_required_source(appliance={appliance}, src_vrf={src_vrf})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF % (src_vrf)
    
    
    return appliancePostBySp(url, data, appliance)


def delete_nat_policies_required_rule(
    appliance: dict,
    src_vrf: str,
    rule_id: str,
) -> dict:
    """
    Delete D-NAT Policies of required rule
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
        rule_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_nat_policies_required_rule(appliance, src_vrf="value", rule_id="value")
    """
    logger.debug(f"delete_nat_policies_required_rule(appliance={appliance}, src_vrf={src_vrf}, rule_id={rule_id})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF_RULE_ID % (src_vrf, rule_id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_nat_policies_required_rule(
    appliance: dict,
    src_vrf: str,
    rule_id: str,
) -> dict:
    """
    Get D-NAT Policies of required rule
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
        rule_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_policies_required_rule(appliance, src_vrf="value", rule_id="value")
    """
    logger.debug(f"get_nat_policies_required_rule(appliance={appliance}, src_vrf={src_vrf}, rule_id={rule_id})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF_RULE_ID % (src_vrf, rule_id)
    
    return applianceGetBySp(url, appliance)


def edit_nat_policies_required_rule(
    appliance: dict,
    src_vrf: str,
    rule_id: str,
    match: Dict[str, Any],
    comment: str = "",
    enable: bool = False,
    gms_marked: bool = False,
    misc: str = "",
    set: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Edit D-NAT Policies of required rule
    
    Args:
        appliance: Appliance dict object with session
        src_vrf: Path parameter
        rule_id: Path parameter
        match: No description
        comment: No description
        enable: No description
        gms_marked: For internal use. Flag to determine if this rule was created by Orchestrator.
        misc: No description
        set: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> edit_nat_policies_required_rule(appliance, src_vrf="value", rule_id="value", match={...})
    """
    logger.debug(f"edit_nat_policies_required_rule(appliance={appliance}, src_vrf={src_vrf}, rule_id={rule_id})")
    
    url = RestURL.VRF_CONFIG_MAPS_SRC_VRF_RULE_ID % (src_vrf, rule_id)
    
    payload = {
        "match": match,
        "comment": comment,
        "enable": enable,
        "gms_marked": gms_marked,
        "misc": misc,
        "set": set,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_return_segments(
    appliance: dict,
) -> dict:
    """
    Return all Segments
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_return_segments(appliance)
    """
    logger.debug(f"get_return_segments(appliance={appliance})")
    
    url = RestURL.VRF_SEGMENTS
    
    return applianceGetBySp(url, appliance)


def add_new_segment(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add new Segment
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_new_segment(appliance)
    """
    logger.debug(f"add_new_segment(appliance={appliance})")
    
    url = RestURL.VRF_SEGMENTS
    
    
    return appliancePostBySp(url, data, appliance)


def delete_required_segment(
    appliance: dict,
    id: str,
) -> dict:
    """
    Delete required segment
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_required_segment(appliance, id="value")
    """
    logger.debug(f"delete_required_segment(appliance={appliance}, id={id})")
    
    url = RestURL.VRF_CONFIG_SEGMENTS_ID % (id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_return_required_segment(
    appliance: dict,
    id: str,
) -> dict:
    """
    Return required Segment
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_return_required_segment(appliance, id="value")
    """
    logger.debug(f"get_return_required_segment(appliance={appliance}, id={id})")
    
    url = RestURL.VRF_CONFIG_SEGMENTS_ID % (id)
    
    return applianceGetBySp(url, appliance)


def modify_existing_segment(
    appliance: dict,
    id: str,
    name: str,
) -> dict:
    """
    Modify existing Segment
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        name: Segment name
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_existing_segment(appliance, id="value", name="example")
    """
    logger.debug(f"modify_existing_segment(appliance={appliance}, id={id})")
    
    url = RestURL.VRF_CONFIG_SEGMENTS_ID % (id)
    
    payload = {
        "name": name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_inter_segment_nat_rules(
    appliance: dict,
) -> dict:
    """
    Returns Inter-Segment S-NAT rules
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_inter_segment_nat_rules(appliance)
    """
    logger.debug(f"get_returns_inter_segment_nat_rules(appliance={appliance})")
    
    url = RestURL.VRF_SNAT_MAP
    
    return applianceGetBySp(url, appliance)


def add_edit_inter_segment_nat(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Add/Edit Inter-Segment S-NAT rules
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_inter_segment_nat(appliance)
    """
    logger.debug(f"add_edit_inter_segment_nat(appliance={appliance})")
    
    url = RestURL.VRF_SNAT_MAP
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def is_segmentation_enabled(appliance: dict) -> bool:
    """
    Check if routing segmentation (VRF) is enabled.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        bool: True if segmentation is enabled, False otherwise
    
    Example:
        >>> if is_segmentation_enabled(appliance):
        ...     print("VRF is enabled")
    """
    try:
        response = get_return_routing_segmentation_enable(appliance)
        return response.get('enable', False)
    except Exception as e:
        logger.error(f"Failed to check segmentation status: {e}")
        return False


def enable_segmentation(appliance: dict) -> dict:
    """
    Enable routing segmentation (VRF) feature.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        dict: API response
    
    Example:
        >>> enable_segmentation(appliance)
    """
    logger.info("Enabling routing segmentation")
    return update_routing_segmentation_enable(appliance, enable=True)


def disable_segmentation(appliance: dict) -> dict:
    """
    Disable routing segmentation (VRF) feature.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        dict: API response
    
    Example:
        >>> disable_segmentation(appliance)
    """
    logger.info("Disabling routing segmentation")
    return update_routing_segmentation_enable(appliance, enable=False)


def get_all_segments(appliance: dict) -> List[Dict[str, Any]]:
    """
    Get all routing segments (VRFs).
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        list: List of segment configurations
    
    Example:
        >>> segments = get_all_segments(appliance)
        >>> for seg in segments:
        ...     print(f"Segment: {seg.get('name')}, ID: {seg.get('segmentId')}")
    """
    logger.info("Retrieving all segments")
    try:
        response = get_return_segments(appliance)
        if isinstance(response, list):
            return response
        elif isinstance(response, dict) and 'segments' in response:
            return response['segments']
        return []
    except Exception as e:
        logger.error(f"Failed to get segments: {e}")
        return []


def get_segment_by_id(appliance: dict, segment_id: str) -> Optional[Dict[str, Any]]:
    """
    Get a specific segment by ID.
    
    Args:
        appliance: Appliance dict object with session
        segment_id: Segment ID (e.g., "0", "1", "2")
    
    Returns:
        dict: Segment data if found, None otherwise
    
    Example:
        >>> segment = get_segment_by_id(appliance, "1")
    """
    logger.debug(f"Looking up segment by ID: {segment_id}")
    
    try:
        return get_return_required_segment(appliance, segment_id)
    except Exception as e:
        logger.error(f"Failed to get segment {segment_id}: {e}")
        return None


def create_segment(
    appliance: dict,
    segment_id: str,
    name: str,
    description: Optional[str] = None,
    **kwargs
) -> dict:
    """
    Create a new routing segment.
    
    Args:
        appliance: Appliance dict object with session
        segment_id: Segment ID (numeric string)
        name: Segment name
        description: Optional description
        **kwargs: Additional segment configuration
    
    Returns:
        dict: API response
    
    Example:
        >>> create_segment(
        ...     appliance,
        ...     segment_id="1",
        ...     name="Corporate",
        ...     description="Corporate network segment"
        ... )
    """
    logger.info(f"Creating segment: {name} (ID={segment_id})")
    
    segment_config = {
        "segmentId": segment_id,
        "name": name
    }
    
    if description:
        segment_config["description"] = description
    
    segment_config.update(kwargs)
    
    return add_new_segment(appliance, data=segment_config)


def delete_segment(appliance: dict, segment_id: str) -> dict:
    """
    Delete a routing segment.
    
    Args:
        appliance: Appliance dict object with session
        segment_id: Segment ID to delete
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_segment(appliance, "1")
    """
    logger.info(f"Deleting segment ID={segment_id}")
    return delete_required_segment(appliance, segment_id)


def get_dnat_policies(appliance: dict) -> Dict[str, Any]:
    """
    Get all D-NAT (destination NAT) policies.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        dict: D-NAT policy configuration
    
    Example:
        >>> policies = get_dnat_policies(appliance)
    """
    logger.info("Retrieving D-NAT policies")
    return get_nat_policies(appliance)


def get_snat_rules(appliance: dict) -> Dict[str, Any]:
    """
    Get inter-segment S-NAT (source NAT) rules.
    
    Args:
        appliance: Appliance dict object with session
    
    Returns:
        dict: S-NAT rules configuration
    
    Example:
        >>> rules = get_snat_rules(appliance)
    """
    logger.info("Retrieving inter-segment S-NAT rules")
    return get_returns_inter_segment_nat_rules(appliance)
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_vrf is a template - customize for your use case")
    return {}

