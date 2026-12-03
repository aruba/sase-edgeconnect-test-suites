"""
Alarm REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: alarm

This module provides framework-integrated wrapper functions that use
the GMS REST session helpers for authentication, logging,
retry logic, and error handling.

Functions:
    - add_acknowledges_alarms_appliance_whose_sequence: Acknowledges alarms on appliance whose sequence IDs are provided in the request body
    - add_acknowledges_alarms_whose_ids_are: Acknowledges alarms whose IDs are provided in the request body
    - get_alarms: Get alarms configuration
    - update_alarms: Update alarms configuration
    - add_returns_active_historical_alarms_appliances: Returns active, historical, or all alarms for appliances whose ids provided in the request body
    - clear_alarms_whose_sequence_ids: Clears alarms whose sequence IDs are provided in the request body
    - clear_alarms_whose_ids_are: Clears alarms whose IDs are provided in the request body
    - get_returns_summary_active_alarms_appliance: Returns summary of active alarms for the appliance
    - delete_specified_customized_alarm_severity: Delete all or specified customized alarm severity
    - get_specified_customized_alarm_severity: Get all or specified customized alarm severity
    - create_customized_alarm_severities: Create customized alarm severities
    - update_customized_alarm_severities: Update customized alarm severities
    - delete_alarm_email_delay: Delete alarm email delay configuration
    - get_alarm_email_delay: Get alarm email delay configuration
    - create_alarm_email_delay: Create alarm email delay configuration
    - update_alarm_email_delay: Update alarm email delay configuration
    - get_orchestrator_and_appliance_alarm: Get Orchestrator and appliance alarm descriptions
    - get_returns_active_closed_historical_orchestrator: Returns active, closed/historical, or all Orchestrator alarms
    - get_returns_active_closed_historical_correlated: Returns active, closed/historical, correlated alarms
    - get_returns_active_closed_historical_root: Returns active, closed/historical, root cause alarms
    - get_returns_appliance_sub_alarms_given: Returns appliance sub-alarms for the given instanceId
    - add_capture_comments_alarms_appliance_whose: Capture comments for alarms on appliance whose sequence IDs are provided in the request body
    - add_capture_comments_alarms_whose_ids: Capture Comments for alarms whose IDs are provided in the request body
    - get_returns_alarm_notification: Returns alarm notification
    - set_alarm_notification: Set alarm notification
    - get_returns_summary_active_orchestrator_alarms: (1) Returns summary of active Orchestrator alarms or summary of active alarms across all appliances (2) Returns summary of active Orchestrator alarms as well as summary of active alarms across all appliances
    - delete_disabled_alarms: Delete disabled alarms configuration
    - get_disabled_alarms: Get all disabled alarms configuration
    - update_disabled_alarms: Update disabled alarms configuration
    - get_alarm_correlation: Get alarm correlation settings
    - update_alarm_correlation: Update alarm correlation settings
    - get_alarm_correlation_status: Get alarm correlation status
    - clear_correlation: Clear all the correlation data.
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


def add_acknowledges_alarms_appliance_whose_sequence(
    acknowledge: bool,
    actions: Optional[List[Dict[str, Any]]] = None,
) -> dict:
    """
    Acknowledges alarms on appliance whose sequence IDs are provided in the request body
    
    Args:
        acknowledge: Ack (true), Un-Ack(false)
        actions: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_ACKNOWLEDGEMENT_APPLIANCE
    
    payload = {
        "acknowledge": acknowledge,
        "actions": actions,
    }
    
    return postGmsRestSession(url, payload)


def add_acknowledges_alarms_whose_ids_are(
    acknowledge: bool,
    ids: List[int],
) -> dict:
    """
    Acknowledges alarms whose IDs are provided in the request body
    
    Args:
        acknowledge: Ack (true), Un-Ack(false)
        ids: Orchestrator alarm IDs
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_ACKNOWLEDGEMENT_GMS
    
    payload = {
        "acknowledge": acknowledge,
        "ids": ids,
    }
    
    return postGmsRestSession(url, payload)


def get_alarms(
) -> dict:
    """
    Get alarms configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CONFIG
    
    return getGmsRestSession(url)


def update_alarms(
    data: dict,
) -> dict:
    """
    Update alarms configuration
    
    Args:
        data: Request payload dict (schema uses dynamic keys)
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CONFIG
    
    
    return postGmsRestSession(url, data)


def add_returns_active_historical_alarms_appliances(
    ne_pks: List[str],
) -> dict:
    """
    Returns active, historical, or all alarms for appliances whose ids provided in the request body
    
    Args:
        ne_pks: Contains appliance IDs
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.APPLIANCE_ALARM
    
    payload = {
        "nePks": ne_pks,
    }
    
    return postGmsRestSession(url, payload)


def clear_alarms_whose_sequence_ids(
    actions: Optional[List[Dict[str, Any]]] = None,
) -> dict:
    """
    Clears alarms whose sequence IDs are provided in the request body
    
    Args:
        actions: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CLEARANCE_APPLIANCE
    
    payload = {
        "actions": actions,
    }
    
    return postGmsRestSession(url, payload)


def clear_alarms_whose_ids_are(
    ids: List[int],
) -> dict:
    """
    Clears alarms whose IDs are provided in the request body
    
    Args:
        ids: Orchestrator alarm IDs
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CLEARANCE_GMS
    
    payload = {
        "ids": ids,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_summary_active_alarms_appliance(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns summary of active alarms for the appliance.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving active alarm summary for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.ALARM_COUNT_APPLIANCE}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def delete_specified_customized_alarm_severity(
) -> dict:
    """
    Delete all or specified customized alarm severity
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CUS_SEVERITY
    
    return deleteGmsRestSession(url)


def get_specified_customized_alarm_severity(
) -> dict:
    """
    Get all or specified customized alarm severity
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CUS_SEVERITY
    
    return getGmsRestSession(url)


def create_customized_alarm_severities(
    data: dict,
) -> dict:
    """
    Create customized alarm severities
    
    Args:
        data: Dict mapping alarm type IDs to severity names (e.g., {"65536": "Critical"})
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CUS_SEVERITY
    
    return postGmsRestSession(url, data)


def update_customized_alarm_severities(
    data: dict,
) -> dict:
    """
    Update customized alarm severities
    
    Args:
        data: Dict mapping alarm type IDs to severity names (e.g., {"65536": "Critical"})
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CUS_SEVERITY
    
    return putGmsRestSession(url, data)


def delete_alarm_email_delay(
) -> dict:
    """
    Delete alarm email delay configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_DELAYEMAIL
    
    return deleteGmsRestSession(url)


def get_alarm_email_delay(
) -> dict:
    """
    Get alarm email delay configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_DELAYEMAIL
    
    return getGmsRestSession(url)


def create_alarm_email_delay(
    duration: int = 0,
) -> dict:
    """
    Create alarm email delay configuration
    
    Args:
        duration: Alarm email delay duration in seconds.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_DELAYEMAIL
    
    payload = {
        "duration": duration,
    }
    
    return postGmsRestSession(url, payload)


def update_alarm_email_delay(
    duration: int = 0,
) -> dict:
    """
    Update alarm email delay configuration
    
    Args:
        duration: Alarm email delay duration in seconds.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_DELAYEMAIL
    
    payload = {
        "duration": duration,
    }
    
    return putGmsRestSession(url, payload)


def get_orchestrator_and_appliance_alarm(
) -> dict:
    """
    Get Orchestrator and appliance alarm descriptions
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_GMS_DESCRIPTION2
    
    return getGmsRestSession(url)


def get_returns_active_closed_historical_orchestrator(
) -> dict:
    """
    Returns active, closed/historical, or all Orchestrator alarms
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_GMS
    
    return getGmsRestSession(url)


def get_returns_active_closed_historical_correlated(
) -> dict:
    """
    Returns active, closed/historical, correlated alarms
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CORRELATED_ALARMS
    
    return getGmsRestSession(url)


def get_returns_active_closed_historical_root(
) -> dict:
    """
    Returns active, closed/historical, root cause alarms
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CORRELATED_RC_ALARMS
    
    return getGmsRestSession(url)


def get_returns_appliance_sub_alarms_given(ne_pk: str, cached: bool = True) -> dict:
    """
    Returns appliance sub-alarms for the given instanceId.
    
    Args:
        ne_pk: Appliance primary key (e.g., '1.NE')
        cached: Get data from cache (True) or from appliance (False). Defaults to True
    
    Returns:
        dict: API response
    """
    logger.debug(f"Retrieving appliance sub-alarms for appliance {ne_pk} (cached={cached})")
    url = f"{GmsRestURL.ALARM_APPLIANCE_SUB_ALARMS}?nePk={ne_pk}&cached={str(cached).lower()}"
    
    return getGmsRestSession(url)


def add_capture_comments_alarms_appliance_whose(
    actions: Optional[List[Dict[str, Any]]] = None,
    note: str = "",
) -> dict:
    """
    Capture comments for alarms on appliance whose sequence IDs are provided in the request body
    
    Args:
        actions: No description
        note: Alarm Comments
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_NOTE_APPLIANCE
    
    payload = {
        "actions": actions,
        "note": note,
    }
    
    return postGmsRestSession(url, payload)


def add_capture_comments_alarms_whose_ids(
    ids: List[int],
    note: str,
) -> dict:
    """
    Capture Comments for alarms whose IDs are provided in the request body
    
    Args:
        ids: Orchestrator alarm IDs
        note: capture GMS Alarm(s) comments
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_NOTE_GMS
    
    payload = {
        "ids": ids,
        "note": note,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_alarm_notification(
) -> dict:
    """
    Returns alarm notification
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_NOTIFICATION
    
    return getGmsRestSession(url)


def set_alarm_notification(
    enable: bool = False,
) -> dict:
    """
    Set alarm notification
    
    Args:
        enable: No description
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_NOTIFICATION
    
    payload = {
        "enable": enable,
    }
    
    return postGmsRestSession(url, payload)


def get_returns_summary_active_orchestrator_alarms(
) -> dict:
    """
    (1) Returns summary of active Orchestrator alarms or summary of active alarms across all appliances (2) Returns summary of active Orchestrator alarms as well as summary of active alarms across all appliances
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALAEM_SUMMARY
    
    return getGmsRestSession(url)


def delete_disabled_alarms(
) -> dict:
    """
    Delete disabled alarms configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_SUPPRESS
    
    return deleteGmsRestSession(url)


def get_disabled_alarms(
) -> dict:
    """
    Get all disabled alarms configuration
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_SUPPRESS
    
    return getGmsRestSession(url)


def update_disabled_alarms(
    action: str,
    alarm_type_ids: List[int],
    appliance_ids: List[str],
) -> dict:
    """
    Update disabled alarms configuration
    
    Args:
        action: 'ENABLE' or 'DISABLE' are possible values. Field can not be empty or null.
        alarm_type_ids: List of alarm type ids. Value can not be null.
        appliance_ids: List of appliance ids. Value can not be null.
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_SUPPRESS
    
    payload = {
        "action": action,
        "alarmTypeIds": alarm_type_ids,
        "applianceIds": appliance_ids,
    }
    
    return postGmsRestSession(url, payload)


def get_alarm_correlation(
) -> dict:
    """
    Get alarm correlation settings
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CORRELATION_SETTINGS
    
    return getGmsRestSession(url)


def update_alarm_correlation(
    correlation_enabled: bool,
    remote_notification_type: str,
) -> dict:
    """
    Update alarm correlation settings
    
    Args:
        correlation_enabled: Enable/Disable alarm correlation
        remote_notification_type: standard / correlated alarms to be sent during remote notification
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CORRELATION_SETTINGS
    
    payload = {
        "correlationEnabled": correlation_enabled,
        "remoteNotificationType": remote_notification_type,
    }
    
    return postGmsRestSession(url, payload)


def get_alarm_correlation_status(
) -> dict:
    """
    Get alarm correlation status
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_CORRELATION_STATUS
    
    return getGmsRestSession(url)


def clear_correlation(
) -> dict:
    """
    Clear all the correlation data.
    
    
    Returns:
        dict: API response
    """
    url = GmsRestURL.ALARM_RESET_CORRELATION
    
    return deleteGmsRestSession(url)


# ============================================================================
# HELPER FUNCTIONS - Common usage patterns
# ============================================================================


def configure_alarm(config: Dict[str, Any], gms: object) -> dict:
    """
    Configure alarm with provided config.
    
    Convenience wrapper that handles common configuration patterns.
    
    Args:
        config: Configuration dictionary
        gms: GMS session object
    
    Returns:
        dict: API response
    
    Example:
        >>> config = {"name": "MyResource", "enabled": True}
        >>> configure_alarm(config, gms)
    """
    logger.info(f"Configuring alarm: {config.get('name', '<unnamed>')}")
    
    # Use available create/update function
    # This is a template - customize based on actual API endpoints
    logger.warning("configure_alarm is a template - customize for your use case")
    return {}


def create_multiple_alarms(configs: List[Dict[str, Any]], gms: object) -> List[dict]:
    """
    Create multiple alarms.
    
    Args:
        configs: List of configuration dictionaries
        gms: GMS session object
    
    Returns:
        list: List of API responses
    
    Example:
        >>> configs = [{"name": "Item1"}, {"name": "Item2"}]
        >>> results = create_multiple_alarms(configs, gms)
    """
    logger.info(f"Creating {len(configs)} alarm(s)")
    
    results = []
    for config in configs:
        try:
            result = configure_alarm(config, gms)
            results.append(result)
        except Exception as e:
            logger.error(f"Failed to create alarm: {e}")
            results.append(None)
    
    logger.debug(f"Created {len([r for r in results if r])} of {len(configs)} alarm(s)")
    return results

