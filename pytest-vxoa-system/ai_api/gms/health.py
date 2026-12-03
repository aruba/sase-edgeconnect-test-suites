"""
Health REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: health

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_returns_health_summary_appliances: Returns health summary of all appliances
    - get_returns_summary_alarms_given_appliance: Returns summary of alarms for a given appliance for that time period
    - get_returns_health_threshold_config: Returns health threshold config
    - update_health_threshold: Update health threshold configuration
    - get_returns_summary_jitter_given_appliance: Returns summary of jitter for a given appliance for that time period
    - get_returns_summary_latency_given_appliance: Returns summary of latency for a given appliance for that time period
    - get_returns_summary_loss_given_appliance: Returns summary of loss for a given appliance for that time period
    - get_returns_summary_mos_given_appliance: Returns summary of mos for a given appliance for that time period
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


def add_returns_health_summary_appliances(
    appliance_ids: List[str],
    from_time: int,
    overlay_id: int,
    to_time: int,
    verticals: List[str],
) -> dict:
    """
    Returns health summary of all appliances
    
    Args:
        appliance_ids: Contains appliance IDs
        from_time: Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time
        overlay_id: Overlay id. -1 == all overlays
        to_time: Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time
        verticals: Contains vertical IDs
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.HEALTH
    
    payload = {
        "applianceIds": appliance_ids,
        "from": from_time,
        "overlayId": overlay_id,
        "to": to_time,
        "verticals": verticals,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_summary_alarms_given_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of alarms for a given appliance for that time period.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving alarm period summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.HEALTH_ALARMPERIODSUMMARY}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_returns_health_threshold_config(
) -> dict:
    """
    Returns health threshold config
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.HEALTH_HEALTHTHRESHOLDCONFIG
    
    return getGmsRestSession(url)


def update_health_threshold(
    alarm: Dict[str, Any],
    bw_utilization: Dict[str, Any],
    jitter: Dict[str, Any],
    latency: Dict[str, Any],
    mos: Dict[str, Any],
    packet_loss: Dict[str, Any],
) -> dict:
    """
    Update health threshold configuration
    
    Args:
        alarm: No description
        bw_utilization: No description
        jitter: No description
        latency: No description
        mos: No description
        packet_loss: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.HEALTH_HEALTHTHRESHOLDCONFIG
    
    payload = {
        "alarm": alarm,
        "bwUtilization": bw_utilization,
        "jitter": jitter,
        "latency": latency,
        "mos": mos,
        "packetLoss": packet_loss,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_summary_jitter_given_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of jitter for a given appliance for that time period.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving jitter period summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.HEALTH_JITTERPERIODSUMMARY}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_returns_summary_latency_given_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of latency for a given appliance for that time period.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving latency period summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.HEALTH_LATENCYPERIODSUMMARY}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_returns_summary_loss_given_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of loss for a given appliance for that time period.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving loss period summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.HEALTH_LOSSPERIODSUMMARY}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def get_returns_summary_mos_given_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of mos for a given appliance for that time period.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving MOS period summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.HEALTH_MOSPERIODSUMMARY}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_health(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure health with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_health(config, gms)
    """
    logger.info(f"Configuring health: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_health is a template - customize for your use case")
    return {}


def create_multiple_healths(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple healths.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_healths(configs, gms)
    """
    logger.info(f"Creating {len(configs)} health(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_health(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create health: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} health(s)")
    return results

