"""
Flow Redirection REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: flowRedirection

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_flow_redirection: Get the flow redirection configuration.
    - add_enable_disable_flow_redirection_add: Enable/disable flow redirection. Add flow redirection peers. 
    - get_flow_redirection_state: Get the flow redirection state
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


def get_flow_redirection(
    appliance: dict,
) -> dict:
    """
    Get the flow redirection configuration.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_flow_redirection(appliance)
    """
    logger.debug(f"get_flow_redirection(appliance={appliance})")
    
    url = RestURL.FLOW_REDIRECTION_CONFIG
    
    return applianceGetBySp(url, appliance)


def add_enable_disable_flow_redirection_add(
    appliance: dict,
    flow_redir: bool,
    flow_redir_enc: bool,
    interface: str,
    peer_ip_status_list: List[Dict[str, Any]],
    wait_time: int,
    user_sync_enc: bool,
    user_sync: bool,
) -> dict:
    """
    Enable/disable flow redirection. Add flow redirection peers. 
    
    Args:
        appliance: Appliance dict object with session
        flow_redir: Enables/disables flow redirection
        flow_redir_enc: Enables/disables flow redirection encryption
        interface: The interface on which flow redirection occurs
        peer_ip_status_list: Peer IPs
        wait_time: Allowable timeout between peers when negotiating which appliance should take ...
        user_sync_enc: Enables/Disables encryption for user profile synchronization
        user_sync: Enables/Disables user profile synchronization
    
    Returns:
        dict: API response
    
    Example:
        >>> add_enable_disable_flow_redirection_add(appliance, flow_redir=True, flow_redir_enc=True)
    """
    logger.debug(f"add_enable_disable_flow_redirection_add(appliance={appliance})")
    
    url = RestURL.FLOW_REDIRECTION_CONFIG
    
    payload = {
        "flow_redir": flow_redir,
        "flow_redir_enc": flow_redir_enc,
        "interface": interface,
        "peerIPStatusList": peer_ip_status_list,
        "wait_time": wait_time,
        "user_sync_enc": user_sync_enc,
        "user_sync": user_sync,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_flow_redirection_state(
    appliance: dict,
) -> dict:
    """
    Get the flow redirection state
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_flow_redirection_state(appliance)
    """
    logger.debug(f"get_flow_redirection_state(appliance={appliance})")
    
    url = RestURL.FLOW_REDIRECTION_STATE
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_flowRedirection(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure flowRedirection with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_flowRedirection("<redacted-ip>", config)
    """
    logger.info(f"Configuring flowRedirection on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_flowRedirection is a template - customize for your use case")
    return {}

