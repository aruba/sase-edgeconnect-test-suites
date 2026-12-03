"""
Statistics REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: statistics

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_aggregate_appliance_statistics: Get aggregate appliance statistics
    - get_aggregate_application_statistics: Get aggregate application statistics
    - get_aggregate_traffic_class_statistics: Get aggregate Traffic Class statistics
    - get_cumulative_linux_ifconfig_statistics: Get cumulative Linux ifconfig statistics for each interface on the appliance
    - get_oldest_minute_and_latest: Get the oldest minute and latest minute for which per minute statistics are available
    - get_specific_minute_statistics_file: Get specific minute statistics file
    - get_real_time_per_second: Get real time per second statistics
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


def get_aggregate_appliance_statistics(
    appliance: dict,
) -> dict:
    """
    Get aggregate appliance statistics
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_aggregate_appliance_statistics(appliance)
    """
    logger.debug(f"get_aggregate_appliance_statistics(appliance={appliance})")
    
    url = RestURL.STATS_AGGREGATE_APPLIANCE
    
    return applianceGetBySp(url, appliance)


def get_aggregate_application_statistics(
    appliance: dict,
) -> dict:
    """
    Get aggregate application statistics
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_aggregate_application_statistics(appliance)
    """
    logger.debug(f"get_aggregate_application_statistics(appliance={appliance})")
    
    url = RestURL.STATS_AGGREGATE_APPLICATION
    
    return applianceGetBySp(url, appliance)


def get_aggregate_traffic_class_statistics(
    appliance: dict,
) -> dict:
    """
    Get aggregate Traffic Class statistics
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_aggregate_traffic_class_statistics(appliance)
    """
    logger.debug(f"get_aggregate_traffic_class_statistics(appliance={appliance})")
    
    url = RestURL.TRAFFIC_CLASS_STATS
    
    return applianceGetBySp(url, appliance)


def get_cumulative_linux_ifconfig_statistics(
    appliance: dict,
) -> dict:
    """
    Get cumulative Linux ifconfig statistics for each interface on the appliance
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_cumulative_linux_ifconfig_statistics(appliance)
    """
    logger.debug(f"get_cumulative_linux_ifconfig_statistics(appliance={appliance})")
    
    url = RestURL.STATS_INTERFACES
    
    return applianceGetBySp(url, appliance)


def get_oldest_minute_and_latest(
    appliance: dict,
) -> dict:
    """
    Get the oldest minute and latest minute for which per minute statistics are available
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_oldest_minute_and_latest(appliance)
    """
    logger.debug(f"get_oldest_minute_and_latest(appliance={appliance})")
    
    url = RestURL.STATS_MINUTE_RANGE
    
    return applianceGetBySp(url, appliance)


def get_specific_minute_statistics_file(
    appliance: dict,
    file: str,
) -> dict:
    """
    Get specific minute statistics file
    
    Args:
        appliance: Appliance dict object with session
        file: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_specific_minute_statistics_file(appliance, file="value")
    """
    logger.debug(f"get_specific_minute_statistics_file(appliance={appliance}, file={file})")
    
    url = RestURL.STATS_MINUTE_STATS_FILE % (file)
    
    return applianceGetBySp(url, appliance)


def get_real_time_per_second(
    appliance: dict,
    filter: str,
    name: str,
    type: str,
) -> dict:
    """
    Get real time per second statistics
    
    Args:
        appliance: Appliance dict object with session
        filter: For traffic Type : 0 - optimized traffic, 1 - passthrough-shaped, 2 - passthr...
        name: No description
        type: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> get_real_time_per_second(appliance, filter="example", name="example")
    """
    logger.debug(f"get_real_time_per_second(appliance={appliance})")
    
    url = RestURL.REALTIME_STATS
    
    payload = {
        "filter": filter,
        "name": name,
        "type": type,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_statistic(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure statistic with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_statistic("<redacted-ip>", config)
    """
    logger.info(f"Configuring statistic on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_statistic is a template - customize for your use case")
    return {}

