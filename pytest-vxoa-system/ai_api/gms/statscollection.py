"""
REST API functions for statscollection

This module provides functions to interact with the Statscollection REST API endpoints.

Auto-generated from OpenAPI specification
"""

from typing import Optional, Dict, Any, Union
from api.common.gmsrestsession import (
    getGmsRestSession,
    postGmsRestSession,
    putGmsRestSession,
    deleteGmsRestSession,
    GmsRestURL
)
from api.common.http_exceptions import EnhancedHTTPException
import logging

logger = logging.getLogger(__name__)


def add_stats_collector(ne_pks):
    """
    Get stats collector assignments for provided appliance ids(NePk)

    Endpoint: POST /statsCollector/associationsByNepks

    Parameters:
        ne_pks (list): Array of appliance nePk strings

    Request Body Schema:
        Array of strings (appliance nePks)
        Example: ["0.NE", "1.NE", "2.NE"]

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_ASSOCIATIONSBYNEPKS
    response = postGmsRestSession(url, ne_pks)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_stats_collector():
    """
    Get stats collector backup configuration

    Endpoint: GET /statsCollector/backup/config

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_BACKUP_CONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_update_stats(backup_config):
    """
    Add or update stats collector backup configuration

    <p><b>&quot;Hourly Schedule - every seven hours starting from effectiveTime&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;hourly&quot;: 7<br /> }<br /> },</p><br /><p><b>&quot;Daily Schedule - every weekday at 2:03 am&quot;<br />&quot;</b>schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431968786,<br /> &quot;endTime&quot;: 1494435986,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyWeekDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Daily Schedule - every day at 2:03 am&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Weekly Schedule - every sun, mon, tue and sat at 1:03 am. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;weekly&quot;: {<br /> &quot;daysOfTheWeek&quot;: [1,2,3,7],<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 1,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - every 2nd day of every 3 months at 12:06 pm. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type3&quot;: {<br /> &quot;day&quot;: 2,<br /> &quot;everyXMonths&quot;: 3<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First Tue of every 4 months at 12:06 pm. Rank - 1,2,3,4 dayOfTheWeek - 1 (Sun), 2(Mon)...7(Sat)&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type4&quot; : {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 3,<br /> &quot;everyXMonths&quot;: 4<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type1&quot; : {<br /> &quot;firstDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - Last day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type2&quot; : {<br /> &quot;lastDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - Jan 2nd every year at 12:02 pm. month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type1&quot;: {<br /> &quot;month&quot;: 1,<br /> &quot;day&quot;: 2 <br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - 1st Monday of Jan every year at 12:02 pm. rank - 1,2,3,4 dayOfTheWeek - 1(Sun), 2(Mon)... 7(Sat) month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type2: {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 2<br /> &quot;month&quot;: 1<br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br />

    Endpoint: POST /statsCollector/backup/config

    Parameters:
        backup_config (dict): Backup configuration object (ScBackupConfigObject)

    Request Body Schema:
        {
            "hostname": string,
            "directory": string,
            "username": string,
            "password": string,
            "port": integer,
            "protocol": integer (1=none, 2=ftp, 3=scp, 4=http, 5=https, 6=sftp),
            "maxBackups": integer,
            "schedule": {
                "effectiveTime": integer,
                "recurrence": object (hourly/daily/weekly/monthly/yearly)
            },
            "description": string,
            "filename": string
        }

    Example:
        add_update_stats({
            "hostname": "backup.example.com",
            "directory": "/backups/stats",
            "username": "backup_user",
            "password": "<redacted>",
            "port": 22,
            "protocol": 3,
            "maxBackups": 10,
            "schedule": {
                "effectiveTime": 1431323520,
                "recurrence": {"hourly": 24}
            }
        })

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_BACKUP_CONFIG
    response = postGmsRestSession(url, backup_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_test_stats(backup_config):
    """
    Test the stats collector backup remote server whether it can connect.

    Protocol : 
    1 - none,
        2 - ftp,
        3 -  scp,
        4 -  http,
        5 - https,
        6 - sftp

    Endpoint: POST /statsCollector/backup/testConnection

    Parameters:
        backup_config (dict): Backup configuration object to test (ScBackupConfigObject)

    Request Body Schema:
        {
            "hostname": string,
            "directory": string,
            "username": string,
            "password": string,
            "port": integer,
            "protocol": integer (1-6),
            "maxBackups": integer (optional),
            "schedule": object (optional),
            "description": string (optional),
            "filename": string (optional)
        }

    Example:
        add_test_stats({
            "hostname": "backup.example.com",
            "directory": "/backups/stats",
            "username": "test_user",
            "password": "<redacted>",
            "port": 22,
            "protocol": 3
        })

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_BACKUP_TESTCONNECTION
    response = postGmsRestSession(url, backup_config)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_whether_stats():
    """
    Get whether stats collector backup uses gms backup configuration

    Endpoint: GET /statsCollector/backup/useGmsConfig

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_BACKUP_USEGMSCONFIG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_whether_stats(useGmsBackupConfig):
    """
    Set whether stats collector backup should use gms backup configuration

    Endpoint: POST /statsCollector/backup/useGmsConfig

    Parameters:
        useGmsBackupConfig (boolean, required): Use gms backup configuration for stats collector.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_BACKUP_USEGMSCONFIG
    data = {}
    if useGmsBackupConfig is not None:
        data["useGmsBackupConfig"] = useGmsBackupConfig

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_health_all_stats_collectors_status():
    """
    Get health status of all stats collectors

    Endpoint: GET /statsCollector/status

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_COLLECTOR_STATUS
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_appliances_network():
    """
    Get appliances in network which are not compitable with new stats collection and needs to be upgraded

    Endpoint: GET /statsCollector/unsupportedAppliances

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_COLLECTOR_UNSUPPORTED_APPLIANCES
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response

