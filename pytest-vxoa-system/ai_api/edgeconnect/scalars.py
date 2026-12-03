"""
Scalars REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: scalars

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_vxoa_scalars: Get the VXOA scalars.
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


def get_vxoa_scalars(
    appliance: dict,
) -> dict:
    """
    Get the VXOA scalars.
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_vxoa_scalars(appliance)
    """
    logger.debug(f"get_vxoa_scalars(appliance={appliance})")
    
    url = RestURL.SCALARS
    
    return applianceGetBySp(url, appliance)