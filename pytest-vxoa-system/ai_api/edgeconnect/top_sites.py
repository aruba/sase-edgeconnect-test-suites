"""
Top Sites REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: topSites

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_list_top_internet_sites: Get list of top internet sites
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


def get_list_top_internet_sites(
    appliance: dict,
) -> dict:
    """
    Get list of top internet sites
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_list_top_internet_sites(appliance)
    """
    logger.debug(f"get_list_top_internet_sites(appliance={appliance})")
    
    url = RestURL.TOP_SITES
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


