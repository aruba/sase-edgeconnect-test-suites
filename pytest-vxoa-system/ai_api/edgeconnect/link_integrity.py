"""
Link Integrity REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: linkIntegrity

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_operation_retrieve_interface_address: GET operation to retrieve interface IP address for a given path
    - add_client_side_post_operation_start: [Client Side] POST operation to start link integrity test
    - add_server_side_post_operation_start: [Server Side] POST operation to start link integrity test
    - get_operation_retrieve_link_integrity: GET operation to retrieve link integrity test status
    - add_post_operation_stop_current_link: POST operation to stop current link integrity test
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


def get_operation_retrieve_interface_address(
    appliance: dict,
    path: str,
) -> dict:
    """
    GET operation to retrieve interface IP address for a given path
    
    Args:
        appliance: Appliance dict object with session
        path: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_retrieve_interface_address(appliance, path="value")
    """
    logger.debug(f"get_operation_retrieve_interface_address(appliance={appliance}, path={path})")
    
    url = RestURL.LINK_INTEGRITY_TEST_INTERFACE_PATH % (path)
    
    return applianceGetBySp(url, appliance)


def add_client_side_post_operation_start(
    appliance: dict,
    test_program: str,
    parameters: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    [Client Side] POST operation to start link integrity test
    
    Args:
        appliance: Appliance dict object with session
        test_program: Test program to use for link integrity test
        parameters: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_client_side_post_operation_start(appliance, test_program="example")
    """
    logger.debug(f"add_client_side_post_operation_start(appliance={appliance})")
    
    url = RestURL.LINK_INTEGRITY_TEST_RUN
    
    payload = {
        "testProgram": test_program,
        "parameters": parameters,
    }
    
    return appliancePostBySp(url, payload, appliance)


def add_server_side_post_operation_start(
    appliance: dict,
    test_program: str,
    parameters: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    [Server Side] POST operation to start link integrity test
    
    Args:
        appliance: Appliance dict object with session
        test_program: Test program to use for link integrity test
        parameters: No description
    
    Returns:
        dict: API response
    
    Example:
        >>> add_server_side_post_operation_start(appliance, test_program="example")
    """
    logger.debug(f"add_server_side_post_operation_start(appliance={appliance})")
    
    url = RestURL.LINK_INTEGRITY_TEST_RUN
    
    payload = {
        "testProgram": test_program,
        "parameters": parameters,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_operation_retrieve_link_integrity(
    appliance: dict,
) -> dict:
    """
    GET operation to retrieve link integrity test status
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_operation_retrieve_link_integrity(appliance)
    """
    logger.debug(f"get_operation_retrieve_link_integrity(appliance={appliance})")
    
    url = RestURL.LINK_INTEGRITY_TEST_STATUS
    
    return applianceGetBySp(url, appliance)


def add_post_operation_stop_current_link(
    appliance: dict,
) -> dict:
    """
    POST operation to stop current link integrity test
    
    
    Returns:
        dict: API response
    
    Example:
        >>> add_post_operation_stop_current_link(appliance)
    """
    logger.debug(f"add_post_operation_stop_current_link(appliance={appliance})")
    
    url = RestURL.LINK_INTEGRITY_TEST_STOP
    
    return appliancePostBySp(url, {}, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_linkIntegrity(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure linkIntegrity with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_linkIntegrity("<redacted-ip>", config)
    """
    logger.info(f"Configuring linkIntegrity on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_linkIntegrity is a template - customize for your use case")
    return {}

