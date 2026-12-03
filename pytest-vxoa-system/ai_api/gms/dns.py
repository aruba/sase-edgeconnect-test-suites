"""
Dns REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: dns

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - get_current_dns_address_and: Get the current DNS IP address and domain names configured for an appliance
"""

import logging
from typing import Optional, List, Dict, Any
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)


logger = logging.getLogger(__name__)


def get_current_dns_address_and(ne_pk: str, cached: bool = True) -> dict:
    """
    Get the current DNS IP address and domain names configured for an appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving DNS IP address and domain names for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.RESOLVER}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)