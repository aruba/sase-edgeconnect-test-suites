"""
License REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: license

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - retrieve_license_management: Retrieves license Management Settings
    - retrieve_licensed_appliances: Retrieves NX licensed appliances
    - retrieve_portal_licensed_appliances: Retrieves portal licensed appliances
    - retrieve_portal_licensed_appliances_get: Retrieves portal licensed appliances
    - add_grant_appliance_base_license_via: Grant an appliance a base license via HPE Aruba Networking EdgeConnect Cloud Portal
    - delete_appliance_license_token_via: Delete an appliance's license token via the appliance
    - add_revoke_appliance_base_license_via: Revoke an appliance a base license via HPE Aruba Networking EdgeConnect Cloud Portal
    - change_appliance_license: Changes ec appliance license settings
    - change_appliance_account_and_license: Changes ec appliance account and license settings
    - retrieve_portal_account_license_summary: Retrieves portal account license summary
    - retrieve_portal_account_license_summary_get: Retrieves portal account license summary for primary and secondary accounts
    - get_appliance_account_nepk: Get the appliance's account by nePk
    - get_discovered_appliance_account_discoveredid: Get the discovered appliance's account by discoveredId
    - retrieve_licensed_appliances_get: Retrieves VX licensed appliances
    
    Helper Functions:
    - configure_license: Configure license wrapper
    - create_multiple_licenses: Create multiple licenses in batch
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


def retrieve_license_management() -> dict:
    """
    Retrieves license Management Settings
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving license management settings")
    url = GmsRestURL.LICENSE_MANAGEMENTSETTINGS
    
    return getGmsRestSession(url)


def retrieve_licensed_appliances() -> dict:
    """
    Retrieves NX licensed appliances
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving NX licensed appliances")
    url = GmsRestURL.LICENSE_NX
    
    return getGmsRestSession(url)


def retrieve_portal_licensed_appliances() -> dict:
    """
    Retrieves portal licensed appliances
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving portal licensed appliances")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE2
    
    return getGmsRestSession(url)


def retrieve_portal_licensed_appliances_get() -> dict:
    """
    Retrieves portal licensed appliances
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving portal licensed appliances (GET)")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE
    
    return getGmsRestSession(url)


def add_grant_appliance_base_license_via() -> dict:
    """
    Grant an appliance a base license via HPE Aruba Networking EdgeConnect Cloud Portal
    
    
    Returns:
        dict: API response
    """
    logger.info("Granting base license to appliance via portal")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE_GRANT
    
    return postGmsRestSession(url, {})


def delete_appliance_license_token_via() -> dict:
    """
    Delete an appliance's license token via the appliance
    
    
    Returns:
        dict: API response
    """
    logger.info("Deleting appliance license token")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE_LICENSE_TOKEN
    
    return deleteGmsRestSession(url)


def add_revoke_appliance_base_license_via() -> dict:
    """
    Revoke an appliance a base license via HPE Aruba Networking EdgeConnect Cloud Portal
    
    
    Returns:
        dict: API response
    """
    logger.info("Revoking base license from appliance via portal")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE_REVOKE
    
    return postGmsRestSession(url, {})


def change_appliance_license(
    license: Dict[str, Any],
) -> dict:
    """
    Changes ec appliance license settings
    
    Args:
        license: No description
    
    Returns:
        dict: API response
    """
    logger.info("Changing appliance license settings")
    url = GmsRestURL.LICENSE_PORTAL_EC
    
    payload = {
        "license": license,
    }
    
    return postGmsRestSession(url, payload)


def change_appliance_account_and_license(
    account: Optional[Dict[str, Any]] = None,
    action: str = "",
    license: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Changes ec appliance account and license settings
    
    Args:
        account: No description
        action: Grant or revoke action for applying EC license. Accepted values: grant, revoke
        license: No description
    
    Returns:
        dict: API response
    """
    logger.info(f"Changing appliance account and license (action: {action})")
    url = GmsRestURL.LICENSE_PORTAL_APPLIANCE_EC_ACCOUNT_LICENSE
    
    payload = {
        "account": account,
        "action": action,
        "license": license,
    }
    
    return postGmsRestSession(url, payload)


def retrieve_portal_account_license_summary() -> dict:
    """
    Retrieves portal account license summary
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving portal account license summary")
    url = GmsRestURL.LICENSE_PORTAL_SUMMARY
    
    return getGmsRestSession(url)


def retrieve_portal_account_license_summary_get() -> dict:
    """
    Retrieves portal account license summary for primary and secondary accounts
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving portal account license summary for accounts")
    url = GmsRestURL.LICENSE_PORTAL_SUMMARY_ACCOUNT
    
    return getGmsRestSession(url)


def get_appliance_account_nepk(ne_pk: str) -> dict:
    """
    Get the appliance's account by nePk.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving appliance account for {ne_pk}")
    url = f"{GmsRestURL.LICENSE_PORTAL_APPLIANCE_ACCOUNT}?nePk={ne_pk}"
    
    return getGmsRestSession(url)


def get_discovered_appliance_account_discoveredid(discovered_id: str) -> dict:
    """
    Get the discovered appliance's account by discoveredId.
    
    Args:
        discovered_id: Discovered appliance ID
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving discovered appliance account for {discovered_id}")
    url = f"{GmsRestURL.LICENSE_PORTAL_APPLIANCE_ACCOUNT_DISCOVERED}?discoveredId={discovered_id}"
    
    return getGmsRestSession(url)


def retrieve_licensed_appliances_get() -> dict:
    """
    Retrieves VX licensed appliances
    
    
    Returns:
        dict: API response
    """
    logger.debug("Retrieving VX licensed appliances")
    url = GmsRestURL.LICENSE_VX
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_license(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure license with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_license(config, gms)
    """
    logger.info(f"Configuring license: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_license is a template - customize for your use case")
    return {}


def create_multiple_licenses(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple licenses.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_licenses(configs, gms)
    """
    logger.info(f"Creating {len(configs)} license(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_license(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create license: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} license(s)")
    return results

