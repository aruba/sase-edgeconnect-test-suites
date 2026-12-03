"""
Debug Files REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: debugFiles

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_debug_files_appliance: Get the debug files on the appliance.
    - add_cancel_zipping_debug_files_appliance: Cancel zipping the debug files on the appliance.
    - get_generate_sys_dump_file_appliance: Generate the Sys Dump file on the appliance.
    - get_status_generating_sys_dump: Get the status of generating Sys Dump file on the appliance.
    - delete_debug_file_appliance: Delete the debug file on the appliance.
    - get_download_debug_file_appliance: Download the debug file on the appliance.
    - add_zip_debug_files_appliance: Zip the debug files on the appliance.
    - get_status_zipping_debug_file: Get the status of zipping the debug file on the appliance.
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


def get_debug_files_appliance(
    appliance: dict,
) -> dict:
    """
    Get the debug files on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_debug_files_appliance(appliance)
    """
    logger.debug(f"get_debug_files_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES
    
    return applianceGetBySp(url, appliance)


def add_cancel_zipping_debug_files_appliance(
    appliance: dict,
    file_name: str = "",
) -> dict:
    """
    Cancel zipping the debug files on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        file_name: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_cancel_zipping_debug_files_appliance(appliance)
    """
    logger.debug(f"add_cancel_zipping_debug_files_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_CANCEL_ZIP_FILES
    
    payload = {
        "fileName": file_name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_generate_sys_dump_file_appliance(
    appliance: dict,
) -> dict:
    """
    Generate the Sys Dump file on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_generate_sys_dump_file_appliance(appliance)
    """
    logger.debug(f"get_generate_sys_dump_file_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_DEBUG_DUMP_GENERATE
    
    return applianceGetBySp(url, appliance)


def get_status_generating_sys_dump(
    appliance: dict,
) -> dict:
    """
    Get the status of generating Sys Dump file on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_status_generating_sys_dump(appliance)
    """
    logger.debug(f"get_status_generating_sys_dump(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_DEBUG_DUMP_STATUS
    
    return applianceGetBySp(url, appliance)


def delete_debug_file_appliance(
    appliance: dict,
    group: str = "",
    local_filename: str = "",
) -> dict:
    """
    Delete the debug file on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        group: The group of the file which need to delete
        local_filename: The name of the file which need to delete
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_debug_file_appliance(appliance)
    """
    logger.debug(f"delete_debug_file_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_DELETE
    
    payload = {
        "group": group,
        "local_filename": local_filename,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_download_debug_file_appliance(
    appliance: dict,
) -> dict:
    """
    Download the debug file on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_download_debug_file_appliance(appliance)
    """
    logger.debug(f"get_download_debug_file_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_DOWNLOAD_FILE
    
    return applianceGetBySp(url, appliance)


def add_zip_debug_files_appliance(
    appliance: dict,
    files: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Zip the debug files on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        files: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_zip_debug_files_appliance(appliance)
    """
    logger.debug(f"add_zip_debug_files_appliance(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_ZIP_FILES
    
    payload = {
        "files": files,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_status_zipping_debug_file(
    appliance: dict,
) -> dict:
    """
    Get the status of zipping the debug file on the appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_status_zipping_debug_file(appliance)
    """
    logger.debug(f"get_status_zipping_debug_file(appliance={appliance})")
    
    url = RestURL.DEBUG_FILES_ZIP_STATUS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_debugFile(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure debugFile with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_debugFile("<redacted-ip>", config)
    """
    logger.info(f"Configuring debugFile on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_debugFile is a template - customize for your use case")
    return {}

