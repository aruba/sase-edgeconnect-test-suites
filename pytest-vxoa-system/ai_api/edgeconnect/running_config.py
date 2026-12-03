"""
Running Config REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: runningConfig

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_start_job_generate_running_config: Start a job to generate running config
    - get_fet_running_config: Fet running config data
    - get_status_backend_handler_job: Get status of the backend handler job 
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


def add_start_job_generate_running_config(
    appliance: dict,
    db_name: str = "",
) -> dict:
    """
    Start a job to generate running config
    
    Args:
        appliance: Appliance dict object with session
        db_name: The file name whose configuration is active.
    
    Returns:
        dict: API response
    
    Example:
        >>> add_start_job_generate_running_config(appliance)
    """
    logger.debug(f"add_start_job_generate_running_config(appliance={appliance})")
    
    url = RestURL.CLI_CONFIG_FOR_DB_ASYNC_GENERATE
    
    payload = {
        "db_name": db_name,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_fet_running_config(
    appliance: dict,
    handle_id: str,
) -> dict:
    """
    Fet running config data
    
    Args:
        appliance: Appliance dict object with session
        handle_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_fet_running_config(appliance, handle_id="value")
    """
    logger.debug(f"get_fet_running_config(appliance={appliance}, handle_id={handle_id})")
    
    url = RestURL.CLI_CONFIG_FOR_DB_ASYNC_RESULT_HANDLE_ID % (handle_id)
    
    return applianceGetBySp(url, appliance)


def get_status_backend_handler_job(
    appliance: dict,
    handle_id: str,
) -> dict:
    """
    Get status of the backend handler job 
    
    Args:
        appliance: Appliance dict object with session
        handle_id: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_status_backend_handler_job(appliance, handle_id="value")
    """
    logger.debug(f"get_status_backend_handler_job(appliance={appliance}, handle_id={handle_id})")
    
    url = RestURL.CLI_CONFIG_FOR_DB_ASYNC_STATUS_HANDLE_ID % (handle_id)
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================



def configure_runningConfig(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure runningConfig with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_runningConfig("<redacted-ip>", config)
    """
    logger.info(f"Configuring runningConfig on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_runningConfig is a template - customize for your use case")
    return {}

