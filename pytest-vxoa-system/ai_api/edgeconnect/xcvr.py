"""
Xcvr REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: xcvr

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_transceiver_status_interface: Get transceiver status for a 10Gig interface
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


def get_transceiver_status_interface(
    appliance: dict,
    interface_name: str,
) -> dict:
    """
    Get transceiver status for a 10Gig interface
    
    Args:
        appliance: Appliance dict object with session
        interface_name: Path parameter
    
    Returns:
        dict: API response
    
    Example:
        >>> get_transceiver_status_interface(appliance, interface_name="value")
    """
    logger.debug(f"get_transceiver_status_interface(appliance={appliance}, interface_name={interface_name})")
    
    url = RestURL.TRANSCEIVER % (interface_name)
    
    return applianceGetBySp(url, appliance)