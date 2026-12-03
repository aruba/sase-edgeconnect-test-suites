"""
File Ops REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: fileOps

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_upload_download_delete_file: Upload, download or delete a file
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


def add_upload_download_delete_file(
    appliance: dict,
    op: str,
    path: str,
    byte_count: float = 0.0,
    bytes: str = "",
    position: float = 0.0,
) -> dict:
    """
    Upload, download or delete a file
    
    Args:
        appliance: Appliance dict object with session
        op: No description
        path: Full path of the file on appliance file system: e.g. /tmp/a.txt
        byte_count: Number of bytes in the byte field. Ignored for read and delete operations. On...
        bytes: Ignored for delete and read operations. For write operation, this string is b...
        position: Read offset in the file when downloading. Ignored for writes and deletes.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_upload_download_delete_file(appliance, op="example", path="example")
    """
    logger.debug(f"add_upload_download_delete_file(appliance={appliance})")
    
    url = RestURL.FILE
    
    payload = {
        "op": op,
        "path": path,
        "byteCount": byte_count,
        "bytes": bytes,
        "position": position,
    }
    
    return appliancePostBySp(url, payload, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_fileOp(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure fileOp with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_fileOp("<redacted-ip>", config)
    """
    logger.info(f"Configuring fileOp on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_fileOp is a template - customize for your use case")
    return {}

