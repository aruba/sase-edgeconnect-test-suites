"""
Url Download REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: urlDownload

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_urldownload_get_status_downloads: GET /urlDownload to get the status of all the downloads performed within last 24 hours.
    - add_check_reachability_url_and_download: Check reachability of a URL and/or download contents
    - get_urldownload_test_result: Get urlDownload test result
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


def get_urldownload_get_status_downloads(
    appliance: dict,
) -> dict:
    """
    GET /urlDownload to get the status of all the downloads performed within last 24 hours.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_urldownload_get_status_downloads(appliance)
    """
    logger.debug(f"get_urldownload_get_status_downloads(appliance={appliance})")
    
    url = RestURL.URL_DOWNLOAD
    
    return applianceGetBySp(url, appliance)


def add_check_reachability_url_and_download(
    appliance: dict,
    timeout: float,
    url: str,
    download: bool = False,
) -> dict:
    """
    Check reachability of a URL and/or download contents
    
    Args:
        appliance: Appliance dict object with session
        timeout: Milliseconds
        url: Tested Url
        download: Download option
    
    Returns:
        dict: API response
    
    Example:
        >>> add_check_reachability_url_and_download(appliance, timeout={...}, url="example", download=True)
    """
    logger.debug(f"add_check_reachability_url_and_download(appliance={appliance})")
    
    url = RestURL.URL_DOWNLOAD_START
    
    payload = {
        "timeout": timeout,
        "url": url,
        "download": download,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_urldownload_test_result(
    appliance: dict,
    id: str,
) -> dict:
    """
    Get urlDownload test result
    
    Args:
        appliance: Appliance dict object with session
        id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_urldownload_test_result(appliance, id="value")
    """
    logger.debug(f"get_urldownload_test_result(appliance={appliance}, id={id})")
    
    url = RestURL.URL_DOWNLOAD_ID % (id)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_urlDownload(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure urlDownload with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_urlDownload("<redacted-ip>", config)
    """
    logger.info(f"Configuring urlDownload on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_urlDownload is a template - customize for your use case")
    return {}

