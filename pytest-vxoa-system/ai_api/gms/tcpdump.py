"""
Tcpdump REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: tcpdump

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_post_operation_start_packet_capture: POST operation to start the packet capture process.
    - get_operation_show_current_packet: GET operation to show current packet capture process status.
    - get_primary_keys_running_tcp: Get the primary keys of all running tcp dumps.
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def add_post_operation_start_packet_capture(
    max_packet: str,
    ne_pks: List[str],
    ip: str = "",
    port: str = "",
    additional_options: str = "",
    circular_storage: bool = False,
    max_size_per_file: int = "100",
    number_of_files: int = "5",
    interfaces: List[Dict[str, Any]] = [],
    snap_length: int = "100",
) -> dict:
    """
    POST operation to start the packet capture process.
    
    Args:
        max_packet: Desired number of packets to capture
        ne_pks: The nePks of the appliances
        ip: Filter only for this IP to capture
        port: Filter only for this port to capture
        additional_options: Additional filter expression for tcpdump
        circular_storage: Enable circular storage
        max_size_per_file: maximum size per file in MB for circular storage
        number_of_files: maximum number of file for circular storage
        interfaces: No description
        snap_length: Snapshot length is the amount of data for each frame that is actually captured 
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TCPDUMP_RUN
    
    payload = {
        "max_packet": max_packet,
        "nePks": ne_pks,
        "ip": ip,
        "port": port,
        "additionalOptions": additional_options,
        "circularStorage": circular_storage,
        "maxSizePerFile": max_size_per_file,
        "numberOfFiles": number_of_files,
        "interfaces": interfaces,
        "snapLength": snap_length,
    }
    
    return postGmsRestSession(url, payload)


def get_operation_show_current_packet(
) -> dict:
    """
    GET operation to show current packet capture process status.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TCPDUMP_STATUS
    
    return getGmsRestSession(url)


def get_primary_keys_running_tcp(
) -> dict:
    """
    Get the primary keys of all running tcp dumps.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.TCPDUMP_TCPDUMPSTATUS
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_tcpdump(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure tcpdump with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_tcpdump(config, gms)
    """
    logger.info(f"Configuring tcpdump: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_tcpdump is a template - customize for your use case")
    return {}


def create_multiple_tcpdumps(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple tcpdumps.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_tcpdumps(configs, gms)
    """
    logger.info(f"Creating {len(configs)} tcpdump(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_tcpdump(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create tcpdump: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} tcpdump(s)")
    return results

