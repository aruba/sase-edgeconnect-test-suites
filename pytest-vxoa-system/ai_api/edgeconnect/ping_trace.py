"""
Ping Trace REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: pingTrace

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_run_ping_traceroute_commands_appliance: Run the ping or traceroute commands on the appliance.
    - delete_stop_running_ping_traceroute_commands: Stop the running the ping or traceroute commands on the appliance.
    - get_result_running_ping_traceroute: Get the result of running the ping or traceroute commands on the appliance.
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


def add_run_ping_traceroute_commands_appliance(
    appliance: dict,
    cmd: str = "",
    ip_hostname: str = "",
    ip_version: int = 0,
    options: str = "",
) -> dict:
    """
    Run the ping or traceroute commands on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        cmd: Ping command or traceroute command
        ip_hostname: Ip or host name.
        ip_version: Ip version - 4 or 6
        options: The options of the ping or traceroute command.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_run_ping_traceroute_commands_appliance(appliance)
    """
    logger.debug(f"add_run_ping_traceroute_commands_appliance(appliance={appliance})")
    
    url = RestURL.PING_TRACE
    
    payload = {
        "cmd": cmd,
        "ip_hostname": ip_hostname,
        "ip_version": ip_version,
        "options": options,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_stop_running_ping_traceroute_commands(
    appliance: dict,
    pid: str,
) -> dict:
    """
    Stop the running the ping or traceroute commands on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        pid: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_stop_running_ping_traceroute_commands(appliance, pid="value")
    """
    logger.debug(f"delete_stop_running_ping_traceroute_commands(appliance={appliance}, pid={pid})")
    
    url = RestURL.PING_TRACE_PID % (pid)
    
    return applianceRestDeleteBySp(url, appliance)


def get_result_running_ping_traceroute(
    appliance: dict,
    pid: str,
) -> dict:
    """
    Get the result of running the ping or traceroute commands on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        pid: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_result_running_ping_traceroute(appliance, pid="value")
    """
    logger.debug(f"get_result_running_ping_traceroute(appliance={appliance}, pid={pid})")
    
    url = RestURL.PING_TRACE_PID % (pid)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_pingTrace(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure pingTrace with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_pingTrace("<redacted-ip>", config)
    """
    logger.info(f"Configuring pingTrace on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_pingTrace is a template - customize for your use case")
    return {}

