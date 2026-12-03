"""
Speed Test REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: speedTest

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_gives_bandwidth_appliance: Gives Bandwidth details of the appliance
    - add_stops_bandwidth_appliance: Stops Bandwidth details of the appliance
    - get_bandwidth_config_appliance: Get Bandwidth Config details of the appliance
    - set_bandwidth_config_appliance: Set Bandwidth Config details of the appliance
    - get_bandwidth_results_and_status: Get Bandwidth Results and Status of testID of the appliance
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


def add_gives_bandwidth_appliance(
    appliance: dict,
    interface: str = "",
    provider: str = "",
) -> dict:
    """
    Gives Bandwidth details of the appliance
    
    Args:
        appliance: Appliance dict object with session
        interface: WAN interface name
        provider: Speed test provider name
    
    Returns:
        dict: API response
    
    Example:
        >>> add_gives_bandwidth_appliance(appliance)
    """
    logger.debug(f"add_gives_bandwidth_appliance(appliance={appliance})")
    
    url = RestURL.SPEED_TEST_START
    
    payload = {
        "interface": interface,
        "provider": provider,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_stops_bandwidth_appliance(
    appliance: dict,
    test_id: str = "",
    interface: str = "",
) -> dict:
    """
    Stops Bandwidth details of the appliance
    
    Args:
        appliance: Appliance dict object with session
        test_id: testID
        interface: WAN interface name
    
    Returns:
        dict: API response
    
    Example:
        >>> add_stops_bandwidth_appliance(appliance)
    """
    logger.debug(f"add_stops_bandwidth_appliance(appliance={appliance})")
    
    url = RestURL.SPEED_TEST_STOP
    
    payload = {
        "testID": test_id,
        "interface": interface,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_bandwidth_config_appliance(
    appliance: dict,
) -> dict:
    """
    Get Bandwidth Config details of the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_bandwidth_config_appliance(appliance)
    """
    logger.debug(f"get_bandwidth_config_appliance(appliance={appliance})")
    
    url = RestURL.SPEED_TEST_CONFIG
    
    return applianceGetBySp(url, appliance)


def set_bandwidth_config_appliance(
    appliance: dict,
    interface: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Set Bandwidth Config details of the appliance
    
    Args:
        appliance: Appliance dict object with session
        interface: WAN interface name
    
    Returns:
        dict: API response
    
    Example:
        >>> set_bandwidth_config_appliance(appliance)
    """
    logger.debug(f"set_bandwidth_config_appliance(appliance={appliance})")
    
    url = RestURL.SPEED_TEST_CONFIG
    
    payload = {
        "interface": interface,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_bandwidth_results_and_status(
    appliance: dict,
    test_id: str,
) -> dict:
    """
    Get Bandwidth Results and Status of testID of the appliance
    
    Args:
        appliance: Appliance dict object with session
        test_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_bandwidth_results_and_status(appliance, test_id="value")
    """
    logger.debug(f"get_bandwidth_results_and_status(appliance={appliance}, test_id={test_id})")
    
    url = RestURL.SPEED_TEST_RESULTS_TEST_ID % (test_id)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_speedTest(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure speedTest with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_speedTest("<redacted-ip>", config)
    """
    logger.info(f"Configuring speedTest on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_speedTest is a template - customize for your use case")
    return {}

