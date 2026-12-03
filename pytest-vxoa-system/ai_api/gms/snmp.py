"""
Snmp REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: snmp

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_snmp: Get SNMP information from GMS cache or appliance
    
Note:
    SNMP configuration functions (enable_snmp_server, configure_snmp_v3_user, etc.) 
    are EdgeConnect appliance operations and should be in edgeconnect/snmp.py module.
    This module contains only GMS orchestrator API functions.
"""

import logging
from typing import Optional, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_snmp(ne_pk: str, cached: bool = True) -> dict:
    """
    Get SNMP information for an appliance from GMS.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response containing SNMP configuration
        
    Example:
        >>> snmp_config = get_snmp('1.NE')
        >>> snmp_live = get_snmp('1.NE', cached=False)
    """
    logger.debug(f"Retrieving SNMP information for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.SNMP}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)
