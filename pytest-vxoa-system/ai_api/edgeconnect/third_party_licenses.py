"""
Third Party Licenses REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: thirdPartyLicenses

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_third_party_licenses: Gets all third party licenses information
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


def get_third_party_licenses(
    appliance: dict,
) -> dict:
    """
    Gets all third party licenses information
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_third_party_licenses(appliance)
    """
    logger.debug(f"get_third_party_licenses(appliance={appliance})")
    
    url = RestURL.THIRD_PARTY_LICENSES
    
    return applianceGetBySp(url, appliance)