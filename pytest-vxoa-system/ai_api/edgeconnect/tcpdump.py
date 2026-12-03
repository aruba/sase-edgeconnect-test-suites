"""
Tcpdump REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: tcpdump

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_operation_download_archive_packet: GET operation to download an archive of packet capture files
    - get_operation_show_number_finished: GET operation to show number of finished processes and total number of processes
    - get_operation_fetch_list_interface: GET operation to fetch list of interface for tcpdump capturing.
    - add_post_operation_start_packet_capture: POST operation to start an packet capture process.
    - get_operation_show_current_packet: GET operation to show current packet capture process status.
    - add_post_operation_stop_current_packet: POST operation to stop current packet capture process.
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


def get_operation_download_archive_packet(
    appliance: dict,
) -> dict:
    """
    GET operation to download an archive of packet capture files
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_download_archive_packet(appliance)
    """
    logger.debug(f"get_operation_download_archive_packet(appliance={appliance})")
    
    url = RestURL.TCPDUMP_DOWNLOAD
    
    return applianceGetBySp(url, appliance)


def get_operation_show_number_finished(
    appliance: dict,
) -> dict:
    """
    GET operation to show number of finished processes and total number of processes
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_show_number_finished(appliance)
    """
    logger.debug(f"get_operation_show_number_finished(appliance={appliance})")
    
    url = RestURL.TCPDUMP_PROGRESS
    
    return applianceGetBySp(url, appliance)


def get_operation_fetch_list_interface(
    appliance: dict,
) -> dict:
    """
    GET operation to fetch list of interface for tcpdump capturing.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_fetch_list_interface(appliance)
    """
    logger.debug(f"get_operation_fetch_list_interface(appliance={appliance})")
    
    url = RestURL.TCPDUMP_INTERFACES
    
    return applianceGetBySp(url, appliance)


def add_post_operation_start_packet_capture(
    appliance: dict,
    max_packet: int,
    additional_options: str = "",
    circular_storage: bool = False,
    max_size_per_file: int = "100",
    number_of_files: int = "5",
    interfaces: List[Dict[str, Any]] = "",
    ip: str = "",
    port: int = "",
    snap_length: int = "100",
) -> dict:
    """
    POST operation to start an packet capture process.
    
    Args:
        appliance: Appliance dict object with session
        max_packet: Desired number of packets to capture
        additional_options: Additoinal filter expression for tcpdump
        circular_storage: Enable circular storage
        max_size_per_file: maximum size per file in MB for circular storage
        number_of_files: maximum number of file for circular storage
        interfaces: No description
        ip: Filter only for this IP to capture
        port: Filter only for this port to capture
        snap_length: Snapshot length is the amount of data for each frame that is actually captured 
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_operation_start_packet_capture(appliance, max_packet=100)
    """
    logger.debug(f"add_post_operation_start_packet_capture(appliance={appliance})")
    
    url = RestURL.TCPDUMP_RUN
    
    payload = {
        "max_packet": max_packet,
        "additionalOptions": additional_options,
        "circularStorage": circular_storage,
        "maxSizePerFile": max_size_per_file,
        "numberOfFiles": number_of_files,
        "interfaces": interfaces,
        "ip": ip,
        "port": port,
        "snapLength": snap_length,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_operation_show_current_packet(
    appliance: dict,
) -> dict:
    """
    GET operation to show current packet capture process status.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_show_current_packet(appliance)
    """
    logger.debug(f"get_operation_show_current_packet(appliance={appliance})")
    
    url = RestURL.TCPDUMP_STATUS
    
    return applianceGetBySp(url, appliance)


def add_post_operation_stop_current_packet(
    appliance: dict,
) -> dict:
    """
    POST operation to stop current packet capture process.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_operation_stop_current_packet(appliance)
    """
    logger.debug(f"add_post_operation_stop_current_packet(appliance={appliance})")
    
    url = RestURL.TCPDUMP_STOP
    
    return appliancePostBySp(url, {}, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_tcpdump(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure tcpdump with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_tcpdump("<redacted-ip>", config)
    """
    logger.info(f"Configuring tcpdump on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_tcpdump is a template - customize for your use case")
    return {}

