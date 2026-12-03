"""
Ip Protocol Numbers REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: ipProtocolNumbers

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_protocol_numbers: Get list of IP Protocol Numbers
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


def get_list_protocol_numbers(
    appliance: dict,
) -> dict:
    """
    Get list of IP Protocol Numbers
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_protocol_numbers(appliance)
    """
    logger.debug(f"get_list_protocol_numbers(appliance={appliance})")
    
    url = RestURL.IP_PROTOCOL_NUMBERS
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


