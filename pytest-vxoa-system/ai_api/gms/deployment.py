"""
Deployment REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: deployment

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    Base API Functions:
    - add_validate_deployment: Validate deployment configuration
    - add_validate_deployment_discovered_appliance: Validate deployment configuration for a discovered appliance
    - get_deployment_appliance_does_direct: Get the deployment configuration of the appliance, does a direct call to the appliance
    - get_deployment_appliance: Get the deployment configuration of the appliance
    
    Helper Functions:
    - configure_deployment: Configure deployment wrapper
    - create_multiple_deployments: Create multiple deployments in batch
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


def add_validate_deployment(
    dp_routes: List[Dict[str, Any]],
    mode_ifs: List[Dict[str, Any]],
    sys_config: Dict[str, Any],
    dhcp_failover: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Validate deployment configuration
    
    Args:
        dp_routes: No description
        mode_ifs: No description
        sys_config: Appliance's system configuration
        dhcp_failover: List of dhcp failover settings configured on the interfaces
    
    Returns:
        dict: API response
    """
    logger.info("Validating deployment configuration")
    url = GmsRestURL.DEPLOYMENT_VALIDATE
    
    payload = {
        "dpRoutes": dp_routes,
        "modeIfs": mode_ifs,
        "sysConfig": sys_config,
        "dhcpFailover": dhcp_failover,
    }
    
    return postGmsRestSession(url, payload)


def add_validate_deployment_discovered_appliance(
    dp_routes: List[Dict[str, Any]],
    mode_ifs: List[Dict[str, Any]],
    sys_config: Dict[str, Any],
    dhcp_failover: Optional[Dict[str, Any]] = None,
) -> dict:
    """
    Validate deployment configuration for a discovered appliance.
    
    Args:
        dp_routes: No description
        mode_ifs: No description
        sys_config: Appliance's system configuration
        dhcp_failover: List of dhcp failover settings configured on the interfaces
    
    Returns:
        dict: API response
    """
    logger.info("Validating deployment configuration for discovered appliance")
    url = GmsRestURL.DEPLOYMENT_VALIDATEDISCOVERED
    
    payload = {
        "dpRoutes": dp_routes,
        "modeIfs": mode_ifs,
        "sysConfig": sys_config,
        "dhcpFailover": dhcp_failover,
    }
    
    return postGmsRestSession(url, payload)


def get_deployment_appliance_does_direct(ne_pk: str) -> dict:
    """
    Get the deployment configuration of the appliance, does a direct call to the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving deployment configuration for appliance {ne_pk} (direct call to appliance)")
    url = f"{GmsRestURL.DEPLOYMENT}?nePk={ne_pk}"
    
    return getGmsRestSession(url)


def get_deployment_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Get the deployment configuration of the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving deployment configuration for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.TUNNELSCONFIGURATION_DEPLOYMENT}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_deployment(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure deployment with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_deployment(config, gms)
    """
    logger.info(f"Configuring deployment: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_deployment is a template - customize for your use case")
    return {}


def create_multiple_deployments(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple deployments.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_deployments(configs, gms)
    """
    logger.info(f"Creating {len(configs)} deployment(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_deployment(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create deployment: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} deployment(s)")
    return results

