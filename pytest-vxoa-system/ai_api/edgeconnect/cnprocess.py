"""
Cnprocess REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: cnprocess

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_state_process: state of process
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


def get_state_process(
    appliance: dict,
) -> dict:
    """
    state of process
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_state_process(appliance)
    """
    logger.debug(f"get_state_process(appliance={appliance})")
    
    url = RestURL.CNPROCESS_STATE
    
    return applianceGetBySp(url, appliance)