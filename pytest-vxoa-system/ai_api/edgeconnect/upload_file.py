"""
Upload File REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: uploadFile

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_uploads_file_local_disk: uploads the file from local disk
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


def add_uploads_file_local_disk(
    appliance: dict,
) -> dict:
    """
    uploads the file from local disk
    
    
    Returns:
        dict: API response
    
    Example:
        >>> add_uploads_file_local_disk(appliance)
    """
    logger.debug(f"add_uploads_file_local_disk(appliance={appliance})")
    
    url = RestURL.UPLOAD_FILE
    
    return appliancePostBySp(url, {}, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_uploadFile(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure uploadFile with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_uploadFile("<redacted-ip>", config)
    """
    logger.info(f"Configuring uploadFile on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_uploadFile is a template - customize for your use case")
    return {}

