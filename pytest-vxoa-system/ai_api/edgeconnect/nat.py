"""
Nat REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: nat

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_nat_maps: Get NAT Maps
    - add_edit_branch_nat_rules: Add/Edit Branch NAT rules
    - delete_nat_map_name: Delete NAT Map by name
    - get_nat_map_name: Get NAT Map by name
    - delete_nat_map_rule: Delete NAT Map Rule
    - get_nat_map_rule: Get NAT Map Rule
    - add_edit_nat_map_rule: Add/Edit NAT Map Rule
    - get_returns_nat_pools: Returns all NAT Pools
    - update_nat_pools: Update NAT Pools
    - delete_nat_pool: Delete NAT Pool by id
    - get_return_nat_pool: Return NAT Pool by id
    - update_nat_pool: Update NAT Pool by id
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


def get_nat_maps(
    appliance: dict,
) -> dict:
    """
    Get NAT Maps
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_maps(appliance)
    """
    logger.debug(f"get_nat_maps(appliance={appliance})")
    
    url = RestURL.BRANCH_NAT_RULES
    
    return applianceGetBySp(url, appliance)


def add_edit_branch_nat_rules(
    appliance: dict,
    map1: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add/Edit Branch NAT rules
    
    Args:
        appliance: Appliance dict object with session
        map1: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_branch_nat_rules(appliance)
    """
    logger.debug(f"add_edit_branch_nat_rules(appliance={appliance})")
    
    url = RestURL.BRANCH_NAT_RULES
    
    payload = {
        "map1": map1,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_nat_map_name(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Delete NAT Map by name
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_nat_map_name(appliance, map_name="value")
    """
    logger.debug(f"delete_nat_map_name(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.NAT_MAPS_MAPNAME % (map_name)
    
    return applianceRestDeleteBySp(url, appliance)


def get_nat_map_name(
    appliance: dict,
    map_name: str,
) -> dict:
    """
    Get NAT Map by name
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_map_name(appliance, map_name="value")
    """
    logger.debug(f"get_nat_map_name(appliance={appliance}, map_name={map_name})")
    
    url = RestURL.NAT_MAPS_MAPNAME % (map_name)
    
    return applianceGetBySp(url, appliance)


def delete_nat_map_rule(
    appliance: dict,
    map_name: str,
    prio: str,
) -> dict:
    """
    Delete NAT Map Rule
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        prio: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_nat_map_rule(appliance, map_name="value", prio="value")
    """
    logger.debug(f"delete_nat_map_rule(appliance={appliance}, map_name={map_name}, prio={prio})")
    
    url = RestURL.NAT_PRIORITY % (map_name, prio)
    
    return applianceRestDeleteBySp(url, appliance)


def get_nat_map_rule(
    appliance: dict,
    map_name: str,
    prio: str,
) -> dict:
    """
    Get NAT Map Rule
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        prio: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_nat_map_rule(appliance, map_name="value", prio="value")
    """
    logger.debug(f"get_nat_map_rule(appliance={appliance}, map_name={map_name}, prio={prio})")
    
    url = RestURL.NAT_PRIORITY % (map_name, prio)
    
    return applianceGetBySp(url, appliance)


def add_edit_nat_map_rule(
    appliance: dict,
    map_name: str,
    prio: str,
    comment: str = "",
    dir: str = "",
    gms_marked: bool = False,
    match: Optional[Dict[str, Any]] = None,
    set: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Add/Edit NAT Map Rule
    
    Args:
        appliance: Appliance dict object with session
        map_name: Path parameter
        prio: Path parameter
        comment: No description
        dir: Traffic direction to perform NAT on. Valid values are ['outbound', 'inbound']
        gms_marked: For internal use. Flag to determine if this rule was created by Orchestrator
        match: No description
        set: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_edit_nat_map_rule(appliance, map_name="value", prio="value")
    """
    logger.debug(f"add_edit_nat_map_rule(appliance={appliance}, map_name={map_name}, prio={prio})")
    
    url = RestURL.NAT_PRIORITY % (map_name, prio)
    
    payload = {
        "comment": comment,
        "dir": dir,
        "gms_marked": gms_marked,
        "match": match,
        "set": set,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_returns_nat_pools(
    appliance: dict,
) -> dict:
    """
    Returns all NAT Pools
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_returns_nat_pools(appliance)
    """
    logger.debug(f"get_returns_nat_pools(appliance={appliance})")
    
    url = RestURL.NAT_POOL_1
    
    return applianceGetBySp(url, appliance)


def update_nat_pools(
    appliance: dict,
    natpool_id: str,
    dir: str,
    name: str,
    pat: float,
    subnet: str,
    comment: str = "",
    segment: str = "",
) -> dict:
    """
    Update NAT Pools
    
    Args:
        appliance: Appliance dict object with session
        natpool_id: Dynamic key: <NATPool Id>
        dir: Traffic direction to perform NAT on. Valid values are ['outbound', 'inbound']
        name: Name of NATPool
        pat: Enable Port Address Translation. Valid values are 0:Disabled or 1:Enabled
        subnet: Pool of IPs to be used for NAT
        comment: User comments
        segment: Segment name
    
    Returns:
        dict: API response
    
    Example:
        >>> update_nat_pools(appliance, dir="example", name="example")
    """
    logger.debug(f"update_nat_pools(appliance={appliance})")
    
    url = RestURL.NAT_POOL_1
    
    # Build payload with dynamic key
    data = {
        natpool_id: {
            "dir": dir,
            "name": name,
            "pat": pat,
            "subnet": subnet,
            "comment": comment,
            "segment": segment,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


def delete_nat_pool(
    appliance: dict,
    id: str,
) -> dict:
    """
    Delete NAT Pool by id
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_nat_pool(appliance, id="value")
    """
    logger.debug(f"delete_nat_pool(appliance={appliance}, id={id})")
    
    url = RestURL.NAT_POOL % (id)
    
    return applianceRestDeleteBySp(url, appliance)


def get_return_nat_pool(
    appliance: dict,
    id: str,
) -> dict:
    """
    Return NAT Pool by id
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_return_nat_pool(appliance, id="value")
    """
    logger.debug(f"get_return_nat_pool(appliance={appliance}, id={id})")
    
    url = RestURL.NAT_POOL % (id)
    
    return applianceGetBySp(url, appliance)


def update_nat_pool(
    appliance: dict,
    id: str,
    dir: str,
    name: str,
    pat: float,
    subnet: str,
    comment: str = "",
    segment: str = "",
) -> dict:
    """
    Update NAT Pool by id
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        dir: Traffic direction to perform NAT on. Valid values are ['outbound', 'inbound']
        name: Name of NATPool
        pat: Enable Port Address Translation. Valid values are 0:Disabled or 1:Enabled
        subnet: Pool of IPs to be used for NAT
        comment: User comments
        segment: Segment name
    
    Returns:
        dict: API response
    
    Example:
        >>> update_nat_pool(appliance, id="value", dir="example", name="example")
    """
    logger.debug(f"update_nat_pool(appliance={appliance}, id={id})")
    
    url = RestURL.NAT_POOL % (id)
    
    payload = {
        "dir": dir,
        "name": name,
        "pat": pat,
        "subnet": subnet,
        "comment": comment,
        "segment": segment,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_nat(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure nat with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_nat("<redacted-ip>", config)
    """
    logger.info(f"Configuring nat on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_nat is a template - customize for your use case")
    return {}

