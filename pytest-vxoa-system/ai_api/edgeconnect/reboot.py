"""
Reboot REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: reboot

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_checks_appliance_requires_reboot: Checks if appliance requires a reboot
    - get_process_info_node: Get the process info of node.
    - get_processes_that_require_restart: Get processes that require restart
    - add_request_process_restarted: Request a process to be restarted
    - get_last_reboot_appliance: Get the Last Reboot Information of the Appliance.
    - get_reboot_state: Get the reboot state.
    - add_request_reboot: Request for reboot.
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


def get_checks_appliance_requires_reboot(
    appliance: dict,
) -> dict:
    """
    Checks if appliance requires a reboot
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_checks_appliance_requires_reboot(appliance)
    """
    logger.debug(f"get_checks_appliance_requires_reboot(appliance={appliance})")
    
    url = RestURL.LICENSE_IS_REBOOT_REQUIRED
    
    return applianceGetBySp(url, appliance)


def get_process_info_node(
    appliance: dict,
) -> dict:
    """
    Get the process info of node.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_process_info_node(appliance)
    """
    logger.debug(f"get_process_info_node(appliance={appliance})")
    
    url = RestURL.CNPROCESS_NODE
    
    return applianceGetBySp(url, appliance)


def get_processes_that_require_restart(
    appliance: dict,
    name: str,
) -> dict:
    """
    Get processes that require restart
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_processes_that_require_restart(appliance, name="value")
    """
    logger.debug(f"get_processes_that_require_restart(appliance={appliance}, name={name})")
    
    url = RestURL.CNPROCESS_RESTART_NAME % (name)
    
    return applianceGetBySp(url, appliance)


def add_request_process_restarted(
    appliance: dict,
    name: str,
    only_if_required: bool = False,
) -> dict:
    """
    Request a process to be restarted
    
    Args:
        appliance: Appliance dict object with session
        name: Path parameter
        only_if_required: Only restart node if restart is required, if false or not provided then force...
    
    Returns:
        dict: API response
    
    Example:
        >>> add_request_process_restarted(appliance, name="value", only_if_required=True)
    """
    logger.debug(f"add_request_process_restarted(appliance={appliance}, name={name})")
    
    url = RestURL.CNPROCESS_RESTART_NAME % (name)
    
    payload = {
        "onlyIfRequired": only_if_required,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_last_reboot_appliance(
    appliance: dict,
) -> dict:
    """
    Get the Last Reboot Information of the Appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_last_reboot_appliance(appliance)
    """
    logger.debug(f"get_last_reboot_appliance(appliance={appliance})")
    
    url = RestURL.LAST_REBOOT_INFORMATION
    
    return applianceGetBySp(url, appliance)


def get_reboot_state(
    appliance: dict,
) -> dict:
    """
    Get the reboot state.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_reboot_state(appliance)
    """
    logger.debug(f"get_reboot_state(appliance={appliance})")
    
    url = RestURL.REBOOT
    
    return applianceGetBySp(url, appliance)


def add_request_reboot(
    appliance: dict,
    apply_before_reboot: Optional[Dict[str, Any]] = None,
    clear_nm: bool = False,
    delay: int = 0,
    next_partition: bool = False,
    reboot_type: str = "",
    save_db: bool = False,
) -> dict:
    """
    Request for reboot.
    
    Args:
        appliance: Appliance dict object with session
        apply_before_reboot: No description
        clear_nm: Clear network memory? Default: false
        delay: Internal delay in seconds after which reboot is initiated
        next_partition: Boot into next partition? Default: false
        reboot_type: Type of reboot? Default: Normal
        save_db: Save database changes? Default: true
    
    Returns:
        dict: API response
    
    Example:
        >>> add_request_reboot(appliance)
    """
    logger.debug(f"add_request_reboot(appliance={appliance})")
    
    url = RestURL.REBOOT
    
    payload = {
        "applyBeforeReboot": apply_before_reboot,
        "clear_nm": clear_nm,
        "delay": delay,
        "next_partition": next_partition,
        "reboot_type": reboot_type,
        "save_db": save_db,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_reboot(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure reboot with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_reboot("<redacted-ip>", config)
    """
    logger.info(f"Configuring reboot on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_reboot is a template - customize for your use case")
    return {}

