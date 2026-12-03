"""
Configdb REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: configdb

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_backup_restore_files_this: Get the backup/restore files information of this appliance.
    - add_backup_current_appliance_new_file: Backup current appliance configuration in a new file.
    - get_download_some_backup_file_computer: Download some backup file to the computer from the appliance.
    - change_appliance_one_stored_specified: Change the configuration of the appliance to the one stored in the specified backup file.
    - add_copy_some_backup_file_tmp: Copy some backup file from /tmp/ to /config/db/ on the appliance.
    - delete_some_existed_backup_file: Delete some existed backup file from this appliance.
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


def get_backup_restore_files_this(
    appliance: dict,
) -> dict:
    """
    Get the backup/restore files information of this appliance.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_backup_restore_files_this(appliance)
    """
    logger.debug(f"get_backup_restore_files_this(appliance={appliance})")
    
    url = RestURL.CONFIGDB_BACKUP
    
    return applianceGetBySp(url, appliance)


def add_backup_current_appliance_new_file(
    appliance: dict,
    from_db_name: str,
    to_db_name: str,
) -> dict:
    """
    Backup current appliance configuration in a new file.
    
    Args:
        appliance: Appliance dict object with session
        from_db_name: The file name whose configuration is active.
        to_db_name: The new file name into which this appliance's configuration will be stored.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_backup_current_appliance_new_file(appliance, from_db_name="example", to_db_name="example")
    """
    logger.debug(f"add_backup_current_appliance_new_file(appliance={appliance})")
    
    url = RestURL.CONFIGDB_BACKUP
    
    payload = {
        "fromDbName": from_db_name,
        "toDbName": to_db_name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_download_some_backup_file_computer(
    appliance: dict,
    db_name: str,
) -> dict:
    """
    Download some backup file to the computer from the appliance.
    
    Args:
        appliance: Appliance dict object with session
        db_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_download_some_backup_file_computer(appliance, db_name="value")
    """
    logger.debug(f"get_download_some_backup_file_computer(appliance={appliance}, db_name={db_name})")
    
    url = RestURL.CONFIGDB_DOWNLOAD_DB_NAME % (db_name)
    
    return applianceGetBySp(url, appliance)


def change_appliance_one_stored_specified(
    appliance: dict,
    db_name: str,
    interface_mapping: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Change the configuration of the appliance to the one stored in the specified backup file.
    
    Args:
        appliance: Appliance dict object with session
        db_name: The name of the backup file.
        interface_mapping: mapping from old interfaces to new interfaces
    
    Returns:
        dict: API response
    
    Example:
        >>> change_appliance_one_stored_specified(appliance, db_name="example")
    """
    logger.debug(f"change_appliance_one_stored_specified(appliance={appliance})")
    
    url = RestURL.CONFIGDB_RESTORE
    
    payload = {
        "dbName": db_name,
        "interfaceMapping": interface_mapping,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_copy_some_backup_file_tmp(
    appliance: dict,
    db_name: str,
    interface_mapping: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Copy some backup file from /tmp/ to /config/db/ on the appliance.
    
    Args:
        appliance: Appliance dict object with session
        db_name: The name of the backup file.
        interface_mapping: mapping from old interfaces to new interfaces
    
    Returns:
        dict: API response
    
    Example:
        >>> add_copy_some_backup_file_tmp(appliance, db_name="example")
    """
    logger.debug(f"add_copy_some_backup_file_tmp(appliance={appliance})")
    
    url = RestURL.CONFIGDB_UPLOAD
    
    payload = {
        "dbName": db_name,
        "interfaceMapping": interface_mapping,
    }
    
    return appliancePostBySp(url, payload, appliance)


def delete_some_existed_backup_file(
    appliance: dict,
    db_name: str,
) -> dict:
    """
    Delete some existed backup file from this appliance.
    
    Args:
        appliance: Appliance dict object with session
        db_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> delete_some_existed_backup_file(appliance, db_name="value")
    """
    logger.debug(f"delete_some_existed_backup_file(appliance={appliance}, db_name={db_name})")
    
    url = RestURL.CONFIGDB_DB_NAME % (db_name)
    
    return applianceRestDeleteBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_configdb(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure configdb with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_configdb("<redacted-ip>", config)
    """
    logger.info(f"Configuring configdb on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_configdb is a template - customize for your use case")
    return {}

