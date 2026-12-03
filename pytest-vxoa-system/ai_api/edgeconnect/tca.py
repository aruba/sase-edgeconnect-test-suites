"""
Tca REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: tca

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_tca: Get all tca data.
    - modify_tca: Modify all tca data
    - get_system_tca_tca: Get system tca by tca id
    - modify_tca_info: Modify the tca info by id
    - get_tunnel_tca: Get all tunnel tca data.
    - get_tca_specified_tunnel_name: Get tca data for a specified tunnel name
    - modify_tunnel_tca_specified_tunnel: Modify tunnel tca data for a specified tunnel name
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


def get_tca(
    appliance: dict,
) -> dict:
    """
    Get all tca data.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_tca(appliance)
    """
    logger.debug(f"get_tca(appliance={appliance})")
    
    url = RestURL.TCA_SYSTEM
    
    return applianceGetBySp(url, appliance)


def modify_tca(
    appliance: dict,
    file_system_utilization: Dict[str, Any],
    lan_side_rx_throughput: Dict[str, Any],
    latency: Dict[str, Any],
    loss_post_fec: Dict[str, Any],
    loss_pre_fec: Dict[str, Any],
    oop_post_poc: Dict[str, Any],
    oop_pre_poc: Dict[str, Any],
    optimized_flows: Dict[str, Any],
    reduction: Dict[str, Any],
    total_flows: Dict[str, Any],
    utilization: Dict[str, Any],
    wan_side_tx_throughput: Dict[str, Any],
) -> dict:
    """
    Modify all tca data
    
    Args:
        appliance: Appliance dict object with session
        file_system_utilization: No description
        lan_side_rx_throughput: No description
        latency: No description
        loss_post_fec: No description
        loss_pre_fec: No description
        oop_post_poc: No description
        oop_pre_poc: No description
        optimized_flows: No description
        reduction: No description
        total_flows: No description
        utilization: No description
        wan_side_tx_throughput: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_tca(appliance, file-system-utilization={...}, lan-side-rx-throughput={...})
    """
    logger.debug(f"modify_tca(appliance={appliance})")
    
    url = RestURL.TCA_SYSTEM
    
    payload = {
        "file-system-utilization": file_system_utilization,
        "lan-side-rx-throughput": lan_side_rx_throughput,
        "latency": latency,
        "loss-post-fec": loss_post_fec,
        "loss-pre-fec": loss_pre_fec,
        "oop-post-poc": oop_post_poc,
        "oop-pre-poc": oop_pre_poc,
        "optimized-flows": optimized_flows,
        "reduction": reduction,
        "total-flows": total_flows,
        "utilization": utilization,
        "wan-side-tx-throughput": wan_side_tx_throughput,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_system_tca_tca(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get system tca by tca id
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_system_tca_tca(appliance, id="value")
    """
    logger.debug(f"get_system_tca_tca(appliance={appliance}, id={id})")
    
    url = RestURL.TCA_SYSTEM_ID % (id)
    
    return applianceGetBySp(url, appliance)


def modify_tca_info(
    appliance: dict,
    id: str,
    ui: Dict[str, Any],
    allow_disable: bool,
    allow_falling: bool,
    allow_rising: bool,
    dft: Dict[str, Any],
    threshold_max: int,
    threshold_min: int,
) -> dict:
    """
    Modify the tca info by id
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
        ui: No description
        allow_disable: Need description here
        allow_falling: Need description here
        allow_rising: Need description here
        dft: No description
        threshold_max: Need description here
        threshold_min: Need description here
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_tca_info(appliance, id="value", ui={...}, allow_disable=True)
    """
    logger.debug(f"modify_tca_info(appliance={appliance}, id={id})")
    
    url = RestURL.TCA_SYSTEM_ID % (id)
    
    payload = {
        "UI": ui,
        "allow_disable": allow_disable,
        "allow_falling": allow_falling,
        "allow_rising": allow_rising,
        "dft": dft,
        "threshold_max": threshold_max,
        "threshold_min": threshold_min,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_tunnel_tca(
    appliance: dict,
) -> dict:
    """
    Get all tunnel tca data.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_tunnel_tca(appliance)
    """
    logger.debug(f"get_tunnel_tca(appliance={appliance})")
    
    url = RestURL.TCA_TUNNEL
    
    return applianceGetBySp(url, appliance)


def get_tca_specified_tunnel_name(
    appliance: dict,
    tunnel_id: str,
) -> dict:
    """
    Get tca data for a specified tunnel name
    
    Args:
        appliance: Appliance dict object with session
        tunnel_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_tca_specified_tunnel_name(appliance, tunnel_id="value")
    """
    logger.debug(f"get_tca_specified_tunnel_name(appliance={appliance}, tunnel_id={tunnel_id})")
    
    url = RestURL.TCA_TUNNEL_TUNNEL_ID % (tunnel_id)
    
    return applianceGetBySp(url, appliance)


def modify_tunnel_tca_specified_tunnel(
    appliance: dict,
    tunnel_id: str,
    a_tunnel_tca_id: str,
    enable: bool,
    falling: Dict[str, Any],
    rising: Dict[str, Any],
) -> dict:
    """
    Modify tunnel tca data for a specified tunnel name
    
    Args:
        appliance: Appliance dict object with session
        tunnel_id: Path parameter
        a_tunnel_tca_id: Dynamic key: <a tunnel tca id>
        enable: Need description here
        falling: No description
        rising: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_tunnel_tca_specified_tunnel(appliance, tunnel_id="value", enable=True, falling={...})
    """
    logger.debug(f"modify_tunnel_tca_specified_tunnel(appliance={appliance}, tunnel_id={tunnel_id})")
    
    url = RestURL.TCA_TUNNEL_TUNNEL_ID % (tunnel_id)
    
    # Build payload with dynamic key
    data = {
        a_tunnel_tca_id: {
            "enable": enable,
            "falling": falling,
            "rising": rising,
        }
    }
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_tca(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure tca with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_tca("<redacted-ip>", config)
    """
    logger.info(f"Configuring tca on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_tca is a template - customize for your use case")
    return {}

