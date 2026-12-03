"""
Log REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: log

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - modify_both_logging_configurations_and: Modify both logging configurations and remote receivers in one request
    - get_logging_configurations_including_minimum: Get logging configurations including minimum log level, maximum log file size and number of log files.
    - modify_logging_configurations_including_minimum: Modify logging configurations including minimum log level, maximum log file size and number of log files.
    - get_remote_logging_receivers: Get remote logging receivers.
    - modify_remote_logging_receivers: Modify remote logging receivers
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


def modify_both_logging_configurations_and(
    appliance: dict,
    remotereceivers: List[Dict[str, Any]],
    logsettings: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Modify both logging configurations and remote receivers in one request
    
    Args:
        appliance: Appliance dict object with session
        remotereceivers: No description
        logsettings: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_both_logging_configurations_and(appliance, remotereceivers={...})
    """
    logger.debug(f"modify_both_logging_configurations_and(appliance={appliance})")
    
    url = RestURL.LOGGING
    
    payload = {
        "remotereceivers": remotereceivers,
        "logsettings": logsettings,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_logging_configurations_including_minimum(
    appliance: dict,
) -> dict:
    """
    Get logging configurations including minimum log level, maximum log file size and number of log files.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_logging_configurations_including_minimum(appliance)
    """
    logger.debug(f"get_logging_configurations_including_minimum(appliance={appliance})")
    
    url = RestURL.LOGGING_CONFIG
    
    return applianceGetBySp(url, appliance)


def modify_logging_configurations_including_minimum(
    appliance: dict,
    auditlog: str,
    flow: str,
    keep_number: int,
    min_priority: str,
    system: str,
    threshold_size: int,
    log_stateful_wan_drops: bool,
    mask_enable: bool = False,
    mask_ipv4: int = 24,
    format_log_enable: bool = False,
) -> dict:
    """
    Modify logging configurations including minimum log level, maximum log file size and number of log files.
    
    Args:
        appliance: Appliance dict object with session
        auditlog: System log facility
        flow: Flow log facility
        keep_number: Keep at most log files
        min_priority: Minimum severity level
        system: Audit log facility
        threshold_size: Start new file when log reaches a certain size, unit is Bytes
        log_stateful_wan_drops: Enable/Disable stateful wan-interface drops log
        mask_enable: Enable/Disable to anonymize
        mask_ipv4: Defines the masking bit. 0 - Mask All, 8 - /8, 16 - /16, 24 - /24. Default is...
        format_log_enable: Enable/Disable masking
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_logging_configurations_including_minimum(appliance, auditlog="example", flow="example", mask_enable=True)
    """
    logger.debug(f"modify_logging_configurations_including_minimum(appliance={appliance})")
    
    url = RestURL.LOGGING_CONFIG
    
    payload = {
        "auditlog": auditlog,
        "flow": flow,
        "keep_number": keep_number,
        "min_priority": min_priority,
        "system": system,
        "threshold_size": threshold_size,
        "logStatefulWanDrops": log_stateful_wan_drops,
        "mask_enable": mask_enable,
        "mask_ipv4": mask_ipv4,
        "format_log_enable": format_log_enable,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_remote_logging_receivers(
    appliance: dict,
) -> dict:
    """
    Get remote logging receivers.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_remote_logging_receivers(appliance)
    """
    logger.debug(f"get_remote_logging_receivers(appliance={appliance})")
    
    url = RestURL.LOGGING_REMOTE
    
    return applianceGetBySp(url, appliance)


def modify_remote_logging_receivers(
    appliance: dict,
    data: dict,
) -> dict:
    """
    Modify remote logging receivers
    
    Args:
        appliance: Appliance dict object with session
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_remote_logging_receivers(appliance)
    """
    logger.debug(f"modify_remote_logging_receivers(appliance={appliance})")
    
    url = RestURL.LOGGING_REMOTE
    
    
    return appliancePostBySp(url, data, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_log(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure log with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_log("<redacted-ip>", config)
    """
    logger.info(f"Configuring log on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_log is a template - customize for your use case")
    return {}

