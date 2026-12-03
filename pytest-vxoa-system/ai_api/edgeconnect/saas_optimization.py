"""
Saas Optimization REST API wrapper functions.

Auto-generated from EdgeConnect OpenAPI specification.
Tag: saasOptimization

This module provides framework-integrated wrapper functions that use
the EdgeConnect REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - get_saas_optimization: Get SaaS Optimization configuration information
    - modify_saas_optimzation: Modify SaaS Optimzation configuration information
    - get_saas_optimization_licensing_status: Get SaaS Optimization licensing status
    - get_saas_optimization_monitoring: Get SaaS Optimization monitoring information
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


def get_saas_optimization(
    appliance: dict,
) -> dict:
    """
    Get SaaS Optimization configuration information
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_saas_optimization(appliance)
    """
    logger.debug(f"get_saas_optimization(appliance={appliance})")
    
    url = RestURL.CLOUD_APPLICATIONS_CONFIG
    
    return applianceGetBySp(url, appliance)


def modify_saas_optimzation(
    appliance: dict,
    application: Optional[List[Dict[str, Any]]] = None,
    enable: bool = False,
    num_pings: float = 0.0,
    ping_src_intf: str = "",
    rtt_interval: float = 0.0,
    user_modifed: bool = False,
) -> dict:
    """
    Modify SaaS Optimzation configuration information
    
    Args:
        appliance: Appliance dict object with session
        application: Collection of CloudApp objects indexed by saas id
        enable: Flag to enable/disable SaaS Optimization
        num_pings: Number of ping requests per ip address when averaging out RTT values
        ping_src_intf: Ping to the specified interface. Format for labels: side/interfaceId. E.g. lan/7
        rtt_interval: How often to run RTT re-calculation (in seconds)
        user_modifed: Flag to tell if configuration has been modified by user (used internally)
    
    Returns:
        dict: API response
    
    Example:
        >>> modify_saas_optimzation(appliance)
    """
    logger.debug(f"modify_saas_optimzation(appliance={appliance})")
    
    url = RestURL.CLOUD_APPLICATIONS_CONFIG
    
    payload = {
        "application": application,
        "enable": enable,
        "num_pings": num_pings,
        "ping_src_intf": ping_src_intf,
        "rtt_interval": rtt_interval,
        "user_modifed": user_modifed,
    }
    
    return appliancePostBySp(url, payload, appliance)


def get_saas_optimization_licensing_status(
    appliance: dict,
) -> dict:
    """
    Get SaaS Optimization licensing status
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_saas_optimization_licensing_status(appliance)
    """
    logger.debug(f"get_saas_optimization_licensing_status(appliance={appliance})")
    
    url = RestURL.CLOUD_APPLICATIONS_LICENSE
    
    return applianceGetBySp(url, appliance)


def get_saas_optimization_monitoring(
    appliance: dict,
) -> dict:
    """
    Get SaaS Optimization monitoring information
    
    
    Returns:
        dict: API response
    
    Example:
        >>> get_saas_optimization_monitoring(appliance)
    """
    logger.debug(f"get_saas_optimization_monitoring(appliance={appliance})")
    
    url = RestURL.CLOUD_APPLICATIONS_MONITOR
    
    return applianceGetBySp(url, appliance)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_saasOptimization(appliance: dict, config: Dict[str, Any]) -> dict:
    """
    Configure saasOptimization with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        appliance: Appliance dict object with session
        config: Configuration dictionary
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_saasOptimization("<redacted-ip>", config)
    """
    logger.info(f"Configuring saasOptimization on appliance {appliance}: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_saasOptimization is a template - customize for your use case")
    return {}

