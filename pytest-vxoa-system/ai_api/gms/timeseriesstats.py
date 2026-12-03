"""
REST API functions for timeseriesstats

This module provides functions to interact with the Timeseriesstats REST API endpoints.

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


def get_appliance_time(nePk, startTime, endTime, granularity, trafficType, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get appliance time series stats data filter by certain query parameters.

    Endpoint: GET /stats3/timeseries/appliance

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_appliance_time(startTime, endTime, granularity, trafficType, limit=None, format=None, ip=None, latest=None):
    """
    Get appliance time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats3/timeseries/appliance

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLIANCE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_appliance_time(nePk, startTime, endTime, granularity, trafficType, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get appliance time series stats data filter by certain query parameters.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: GET /stats3/timeseries/appliance

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_TIMESERIES_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_appliance_time(startTime, endTime, granularity, trafficType, limit=None, format=None, ip=None, latest=None):
    """
    Get appliance time series stats data filter by certain query parameters and certain appliance IDs.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: POST /stats3/timeseries/appliance

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_TIMESERIES_APPLIANCE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_stats_appliance(nePk, startTime, endTime):
    """
    Stats of appliance Process State.

    Endpoint: GET /stats/timeseries/applianceProcessState

    Parameters:
        nePk (string, required): nepk id
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLIANCEPROCESSSTATE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_availability_tunnel(nePk, date, overlayId, tunType, granularity):
    """
    Get availability tunnel timeseries data.

    Endpoint: GET /stats/timeseries/availability/tunnel

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        overlayId (string, required): Use this API to get all the tunnels between a list of appliances. For all physical tunnels, set overlayId to 0. For all bonded tunnels, set overlayId to 'all'. For a specific overlay, you can set overlayId to the overlay ID
        tunType (number, required): Possible Tunnel type values for overlays are : 0 – SD-WAN, 2 – Breakout, 3 – Services. And Possible Tunnel type values for underlays are: 1 - Underlay, 2 – Pass through, 3 – Services.
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_AVAILABILITY_TUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if date is not None:
        query_params.append(f"date={date}")
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if tunType is not None:
        query_params.append(f"tunType={tunType}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_availability_interface(nePk, date, ifName, granularity):
    """
    Get availability interface timeseries data.

    Endpoint: GET /stats/timeseries/availability/interface

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        ifName (string, required): Interface Id
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_AVAILABILITY_INTERFACE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if date is not None:
        query_params.append(f"date={date}")
    if ifName is not None:
        query_params.append(f"ifName={ifName}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_availability_appliance(nePk, date, granularity):
    """
    Get availability appliance timeseries data.

    Endpoint: GET /stats/timeseries/availability/appliance

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_AVAILABILITY_APPLIANCE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if date is not None:
        query_params.append(f"date={date}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_application_time(startTime, endTime, application, nePk=None, groupPk=None, format=None, total=None, latest=None):
    """
    Get new application time series stats data filter by certain query parameters.

    Endpoint: GET /stats/timeseries/application2

    Parameters:
        nePk (string, optional): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        application (string, required): Filter for data which belongs to application with name {application}
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        total (boolean, optional): get all app's total value
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLICATION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if application is not None:
        query_params.append(f"application={application}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if format is not None:
        query_params.append(f"format={format}")
    if total is not None:
        query_params.append(f"total={total}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_application_time(startTime, endTime, application, format=None, total=None, latest=None):
    """
    Get new application time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats/timeseries/application2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        application (string, required): Filter for data which belongs to application with name {application}
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        total (boolean, optional): get all app's total value
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLICATION
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if application is not None:
        query_params.append(f"application={application}")
    if format is not None:
        query_params.append(f"format={format}")
    if total is not None:
        query_params.append(f"total={total}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_user_time(startTime, endTime, user):
    """
    Get new user time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats/timeseries/user2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        user (string, required): Filter for data which belongs to application with name {application}

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_USER
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if user is not None:
        query_params.append(f"user={user}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_timeseries_ddos(startTime, endTime, granularity, statIds, nePk, limit=None):
    """
    Get timeseries DDoS Peak And Peak Drop Rate stats data filter by query parameters.

    Endpoint: POST /stats/timeseries/ddosTopTalkers

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        statIds (integer, required): Filtering based on stats id. Possible values: For Flow Count 10,11,12,15 and For Violations Count 13,14
        limit (integer, optional): This parameter should be provided together with {limit} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePk (string, required): An appliance id in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DDOSPEAKANDPEAKDROPRATEA
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if statIds is not None:
        query_params.append(f"statIds={statIds}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_ddos(startTime, endTime, granularity, zoneId, metric, protocol, statIds, classification, nePk, limit=None):
    """
    Get timeseries DDoS Total stats data filter by query parameters.

    This operation is used to retrieve DDoS Total timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/ddosTotalStats

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        zoneId (integer, required): Filtering based on zone id.
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows
        protocol (integer, required): Filtering based on protocol. 0 - All, 1 - TCP, 2 - UDP and 4 - Others
        statIds (integer, required): Filtering based on stats id. Possible values: 3,4,5,6,7
        classification (integer, required): Filtering based on classification. Possible values: For Zone 1 and For Source 2
        limit (integer, optional): This parameter should be provided together with {limit} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DDOSTOTALSTATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if zoneId is not None:
        query_params.append(f"zoneId={zoneId}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if statIds is not None:
        query_params.append(f"statIds={statIds}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_ddos(startTime, endTime, granularity, zoneId, metric, statIds, nePk, limit=None):
    """
    Get timeseries DDoS Src Ip Sample10 stats data filter by query parameters.

    This operation is used to retrieve DDoS Src Ip Sample10 timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/ddosSrcIpSample10

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        zoneId (integer, required): Filtering based on zone id.
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows.
        statIds (integer, required): Filtering based on stats id. Possible values: 8,9
        limit (integer, optional): This parameter should be provided together with {limit} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DDOSSRCIPSAMPLE10
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if zoneId is not None:
        query_params.append(f"zoneId={zoneId}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if statIds is not None:
        query_params.append(f"statIds={statIds}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_ddos(startTime, endTime, granularity, statIds, nePk, limit=None):
    """
    Get timeseries DDoS Top Talkers stats data filter by query parameters.

    This operation is used to retrieve DDoS Top Talkers timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/ddosTopTalkers

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        statIds (integer, required): Filtering based on stats id. Possible values: For Flow Count 10,11,12,15 and For Violations Count 13,14
        limit (integer, optional): This parameter should be provided together with {limit} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DDOSTOPTALKERS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if statIds is not None:
        query_params.append(f"statIds={statIds}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(startTime, endTime, protocol, metric, classification, nePk):
    """
    Get timeseries ADDoS Base Line Max Timestamp stats data filter by query parameters.

    Endpoint: POST /stats/timeseries/addos/trends/baselineAllZone

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        protocol (integer, required): Filtering based on  protocol. 0 - All, 1 - TCP, 2 - UDP, and 4 - Others
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2.
        nePk (string, required): An appliance id in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_MAXTIMESTAMP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_addos(timestamp, nePk):
    """
    Get timeseries ADDoS Base Line Segment Zone Flow Utilization stats data filter by query parameters.

    This operation is used to retrieve ADDoS Base Line Segment Zone Flow Utilization timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/segmentZoneFlowUtilization

    Parameters:
        timestamp (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range. Pass value retrived from maxTimestamp API
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_SEGMENTZONEFLOWUTILIZATIONF
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(timestamp, metric, classification, nePk):
    """
    Get timeseries ADDoS Base Line Segment Zone Protocol stats data filter by query parameters.

    This operation is used to retrieve ADDoS Base Line Segment Zone Protocol timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/segmentZoneProtocol

    Parameters:
        timestamp (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second and 3 - Embryonic Two-Way flows
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_SEGMENTZONEPROTOCOL
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(timestamp, zoneId, segmentId, nePk):
    """
    Get timeseries ADDoS Base Line Segment Zone View stats data filter by query parameters.

    This operation is used to retrieve ADDoS Base Line Segment Zone View timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/segmentZoneView

    Parameters:
        timestamp (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        zoneId (integer, required): Filtering based on Zone id.
        segmentId (integer, required): Filtering based on  Segment id.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_SEGMENTZONEVIEW
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if zoneId is not None:
        query_params.append(f"zoneId={zoneId}")
    if segmentId is not None:
        query_params.append(f"segmentId={segmentId}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(timestamp, nePk):
    """
    Get timeseries ADDoS Base Line Total Flow Utilization  stats data filter by query parameters.

    This operation is used to retrieve ADDoS Base Line Total Flow Utilization timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/totalFlowUtilization

    Parameters:
        timestamp (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_TOTALFLOWUTILIZATIONF
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(timestamp, nePk):
    """
    Get timeseries ADDoS Segment Flow Utilization stats data filter by query parameters.

    This operation is used to retrieve ADDoS Segment Flow Utilization timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/segmentFlowUtilization

    Parameters:
        timestamp (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_SEGMENTFLOWUTILIZATIONF
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(startTime, endTime, segmentId, zoneId, metric, classification, nePk):
    """
    Get timeseries ADDoS Trends Baseline Segment Zone stats data filter by query parameters.

    This operation is used to retrieve ADDoS Trends Baseline Segment Zone timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/trends/baselineSegmentZone

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        segmentId (integer, required): Filtering based on segment id.
        zoneId (integer, required): Filtering based on  zone id.
        metric (integer, required): Filtering based on  metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_TRENDS_BASELINESEGMENTZONE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if segmentId is not None:
        query_params.append(f"segmentId={segmentId}")
    if zoneId is not None:
        query_params.append(f"zoneId={zoneId}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(startTime, endTime, segmentId, protocol, metric, classification, nePk):
    """
    Get timeseries ADDoS Trends Baseline Segment stats data filter by query parameters.

    This operation is used to retrieve ADDoS Trends Baseline Segment timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/trends/baselineSegment

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        segmentId (integer, required): Filtering based on segment id.
        protocol (integer, required): Filtering based on  protocol. 0 - All, 1 - TCP, 2 - UDP, and 4 - Others
        metric (integer, required): Filtering based on  metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_TRENDS_BASELINESEGMENT
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if segmentId is not None:
        query_params.append(f"segmentId={segmentId}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(startTime, endTime, zoneId, protocol, metric, classification, nePk):
    """
    Get timeseries ADDoS Trends Baseline Zone stats data filter by query parameters.

    This operation is used to retrieve ADDoS Trends Baseline Zone timeseries stats, you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/trends/baselineZone

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        zoneId (integer, required): Filtering based on  zone id.
        protocol (integer, required): Filtering based on  protocol. 0 - All, 1 - TCP, 2 - UDP, and 4 - Others
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows.
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_TRENDS_BASELINEZONE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if zoneId is not None:
        query_params.append(f"zoneId={zoneId}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_addos(startTime, endTime, protocol, metric, classification, nePk):
    """
    Get timeseries ADDoS Trends Baseline All Zone data filter by query parameters.

    This operation is used to retrieve ADDoS Trends Baseline All Zone timeseries stats, you need to pass a request body containing appliance ids  that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/addos/trends/baselineAllZone

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        protocol (integer, required): Filtering based on  protocol. 0 - All, 1 - TCP, 2 - UDP, and 4 - Others
        metric (integer, required): Filtering based on metric. 0 - Concurrent flows, 1 - Embryonic flows, 2 - Flows per second, and 3 - Embryonic Two-Way flows
        classification (integer, required): Filtering based on classification.  Possible values: For Zone 1 and For Source 2.
        nePk (string, required): An appliance id in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_ADDOS_TRENDS_BASELINEALLZONE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if classification is not None:
        query_params.append(f"classification={classification}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_allowed(startTime, endTime, granularity, allowed, category, top=None, nePks=None):
    """
    Get timeseries Allowed Denied URL data filter by query parameters.

    Endpoint: POST /stats/timeseries/secureWebServices/allowedDeniedCategoryUrl

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        allowed (boolean, required): Data allowed filtering.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator
        category (array, required): An array of category Name in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_ALLOWEDDENIEDURL
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if allowed is not None:
        query_params.append(f"allowed={allowed}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if category is not None:
        data["category"] = category

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_src(startTime, endTime, granularity, allowed, url, category, top=None, nePks=None):
    """
    Get timeseries Src IP of allowed denied URL data filter by query parameters.

    Endpoint: POST /stats/timeseries/secureWebServices/allowedDeniedUrlSrcIp

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        allowed (boolean, required): Data allowed filtering.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator
        url (array, required): An array of URLs in Orchestrator
        category (array, required): An array of category Name in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_ALLOWEDDENIEDURLSRCIP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if allowed is not None:
        query_params.append(f"allowed={allowed}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if url is not None:
        data["url"] = url
    if category is not None:
        data["category"] = category

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_allowed(startTime, endTime, granularity, allowed, top=None, nePks=None):
    """
    Get timeseries Allowed Denied Category data filter by query parameters.

    This operation is used to retrieve allowed denied categories timeseries stats, you need to pass a request body containing appliance ids and allowed or denied categories (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/secureWebServices/allowedDeniedCategory

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        allowed (boolean, required): Data allowed filtering.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_ALLOWEDDENIEDCATEGORY
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if allowed is not None:
        query_params.append(f"allowed={allowed}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_allowed(startTime, endTime, granularity, allowed, category, top=None, nePks=None):
    """
    Get timeseries Allowed Denied Category URL data filter by query parameters.

    This operation is used to retrieve allowed denied categories URL timeseries stats, you need to pass a request body containing appliance ids and allowed or denied categories (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/secureWebServices/allowedDeniedCategoryUrl

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        allowed (boolean, required): Data allowed filtering.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator
        category (array, required): An array of category Name in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_ALLOWEDDENIEDCATEGORYURL
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if allowed is not None:
        query_params.append(f"allowed={allowed}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if category is not None:
        data["category"] = category

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_top(startTime, endTime, granularity, srcIp, top=None, nePks=None):
    """
    Get timeseries Top src-ip based on the flow count and corresponding top domains/urls it is reaching out to, data filter by query parameters.

    Endpoint: POST /stats/timeseries/secureWebServices/srcIpUrl

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator
        srcIp (array, required): An array of SRC IP in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_SRCIP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if srcIp is not None:
        data["srcIp"] = srcIp

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_top(startTime, endTime, granularity, srcIp, top=None, nePks=None):
    """
    Get timeseries top domains/urls it is reaching out to src Ip, data filter by query parameters.

    This operation is used to retrieve top domains/urls it is reaching out to Src IP, you need to pass a request body containing appliance ids and allowed or denied categories (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/timeseries/secureWebServices/srcIpUrl

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): limit number, maximum is 50
        nePks (array, optional): An array of appliance ids in Orchestrator
        srcIp (array, required): An array of SRC IP in Orchestrator

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_SRCIPURL
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if srcIp is not None:
        data["srcIp"] = srcIp

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_total(startTime, endTime, granularity, nePk):
    """
    Get timeseries Total flows, DeniedFlows, High Risk Urls Flows, High Risk Ips Flows, Url Lookup Flows, Url Lookup Success, Network Queries Sent, data filter by query parameters.

    Endpoint: POST /stats/timeseries/secureWebServices/configStats

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        nePk (string, required): An appliance id in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECUREWEBSERVICES_CONFIGSTATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_timeseries_syn(startTime, endTime, granularity, nePk):
    """
    Get timeseries syn cookie IP reputation stats data filter by query parameters.

    Endpoint: POST /stats/timeseries/synCookie/ipReputation

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        nePk (string, required): An appliance id in Orchestrator

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SYNCOOKIE_IPREPUTATION
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePk is not None:
        data["nePk"] = nePk

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_wan_optimization(nePk, startTime, endTime, granularity, limit=None):
    """
    Get WAN Optimization (i.e. boost) time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/boost

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_BOOST
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_power_supply(nePk, startTime, endTime, granularity, limit=None):
    """
    Get power supply time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/powerSupplyStats

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_POWERSUPPLYSTATS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_dscp_time(startTime, endTime, granularity, trafficType, dscp, nePk=None, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get dscp time series stats data filter by certain query parameters.

    Endpoint: GET /stats3/timeseries/dscp

    Parameters:
        nePk (string, optional): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        dscp (integer, required): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DSCP
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_dscp_time(startTime, endTime, granularity, trafficType, dscp, limit=None, format=None, ip=None, latest=None):
    """
    Get dscp time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats3/timeseries/dscp

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        dscp (integer, required): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_DSCP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_dscp_time(startTime, endTime, granularity, trafficType, dscp, nePk=None, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get dscp time series stats data filter by certain query parameters.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: GET /stats3/timeseries/dscp

    Parameters:
        nePk (string, optional): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        dscp (integer, required): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_TIMESERIES_DSCP
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_dscp_time(startTime, endTime, granularity, trafficType, dscp, limit=None, format=None, ip=None, latest=None):
    """
    Get dscp time series stats data filter by certain query parameters and certain appliance IDs.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: POST /stats3/timeseries/dscp

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        dscp (integer, required): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_TIMESERIES_DSCP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_flow_time(nePk, startTime, endTime, granularity, trafficType, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get flow time series stats data filter by certain query parameters.

    Endpoint: GET /stats/timeseries/flow/all

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_FLOW
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_flow_time(startTime, endTime, granularity, trafficType, flowType, limit=None, format=None, ip=None, latest=None):
    """
    Get flow time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats/timeseries/flow

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        flowType (string, required): Filter for data which belongs to a certain flow type.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_FLOW
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if flowType is not None:
        query_params.append(f"flowType={flowType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_flow_time(nePk, startTime, endTime, granularity, trafficType, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get flow time series stats data filter by certain query parameters.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: GET /stats/timeseries/flow/all

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_FLOW_ALL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_interface_time(nePk, startTime, endTime, granularity, trafficType, interfaceName=None, limit=None):
    """
    Get interface time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/interface

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        interfaceName (string, optional): Filter for data which belongs to interface with name {interface}
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_INTERFACE
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if interfaceName is not None:
        query_params.append(f"interfaceName={interfaceName}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_interface_overlay(nePk, startTime, endTime, granularity, overlay=None, tunnelType=None, labelId=None, isWanSide=None, interfaceName=None, limit=None):
    """
    Get interface overlay transport time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/interfaceOverlay

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        tunnelType (integer, optional): Possible Tunnel type values for overlays are : 0 – SD-WAN, 2 – Breakout, 3 – Services. And Possible Tunnel type values for underlays are: 1 - Underlay, 2 – Pass through, 3 – Services.
        labelId (integer, optional): Label internal id
        isWanSide (boolean, optional): Get WAN side data (true) or LAN side data (false)
        interfaceName (string, optional): Interface name
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_INTERFACEOVERLAY
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if tunnelType is not None:
        query_params.append(f"tunnelType={tunnelType}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if isWanSide is not None:
        query_params.append(f"isWanSide={isWanSide}")
    if interfaceName is not None:
        query_params.append(f"interfaceName={interfaceName}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_internaldrops_time(nePk, startTime, endTime, granularity, limit=None):
    """
    Get internalDrops time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/internalDrops

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_INTERNALDROPS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_time_series(nePk, startTime, endTime, granularity, tunnelAlias, tunnel=None, format=None, limit=None):
    """
    Get time series jitter stats data filter by query parameters.

    Endpoint: GET /stats/timeseries/jitter

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        tunnel (string, optional): Filter for data which belongs to tunnel with name. This parameter will be deprecated, pleas use tunnelAlias.
        tunnelAlias (string, required): Filter for data which belongs to tunnel with alias
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_JITTER
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if tunnel is not None:
        query_params.append(f"tunnel={tunnel}")
    if tunnelAlias is not None:
        query_params.append(f"tunnelAlias={tunnelAlias}")
    if format is not None:
        query_params.append(f"format={format}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_memory_statistics(startTime, endTime):
    """
    Get memory statistics data of the appliance IDs for the specified duration of time.

    Endpoint: POST /stats/timeseries/memory

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_MEMORY
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_memory_statistics(startTime, endTime, key=None):
    """
    Get memory statistics data in specific time range

    Endpoint: GET /stats/timeseries/metrics

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        key (string, optional): For now it should be empty

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_METRICS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if key is not None:
        query_params.append(f"key={key}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_mean_opinion(nePk, startTime, endTime, granularity, tunnelAlias, tunnel=None, limit=None):
    """
    Get Mean Opinion Score time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/mos

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        tunnel (string, optional): Filter for data which belongs to tunnel with name. This parameter will be deprecated, please use tunnelAlias
        tunnelAlias (string, required): Filter for data which belongs to tunnel with alias.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_MOS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if tunnel is not None:
        query_params.append(f"tunnel={tunnel}")
    if tunnelAlias is not None:
        query_params.append(f"tunnelAlias={tunnelAlias}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_security_policy(nePk, startTime, endTime, granularity, fromZone, toZone):
    """
    Get security policy time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/securityPolicy

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        fromZone (string, required): Limit the id of source zone from which the traffic passes through.
        toZone (string, required): Limit the id of destination zone to which the traffic goes.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SECURITYPOLICY
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if fromZone is not None:
        query_params.append(f"fromZone={fromZone}")
    if toZone is not None:
        query_params.append(f"toZone={toZone}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_shaper_time(startTime, endTime, granularity, trafficClass, direction, nePk=None, groupPk=None, ip=None, format=None, limit=None):
    """
    Get Shaper time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: GET /stats/timeseries/shaper

    Parameters:
        nePk (string, optional): nePk is the device key assigned by Orchestrator, usually look like '0.NE'.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, required): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        direction (integer, required): 0 - Outbound/1 - Inbound
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SHAPER
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if direction is not None:
        query_params.append(f"direction={direction}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if format is not None:
        query_params.append(f"format={format}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_shaper_time(startTime, endTime, granularity, trafficClass, direction, ip=None, format=None):
    """
    Get Shaper time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats/timeseries/shaper

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, required): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        direction (integer, required): 0 - Outbound/1 - Inbound
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_SHAPER
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if direction is not None:
        query_params.append(f"direction={direction}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_traffic_class(startTime, endTime, granularity, trafficType, trafficClass, nePk=None, groupPk=None, limit=None, format=None, ip=None, latest=None):
    """
    Get traffic class time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/trafficClass

    Parameters:
        nePk (string, optional): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        trafficType (string, required): Filter for data for given traffic type
        trafficClass (integer, required): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_TRAFFICCLASS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_traffic_class(startTime, endTime, granularity, trafficType, trafficClass, limit=None, format=None, ip=None, latest=None):
    """
    Get traffic class time series stats data filter by certain query parameters and certain appliance IDs.

    Endpoint: POST /stats/timeseries/trafficClass

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        trafficClass (integer, required): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_TRAFFICCLASS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_tunnel_time(nePk, startTime, endTime, granularity, tunnelAlias, metric, limit=None, format=None, ip=None, overlay=None):
    """
    Get tunnel time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats3/timeseries/tunnel

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        tunnelAlias (string, required): Filter for data which belongs to tunnel with name {tunnelAlias}
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        overlay (string, optional): Overlay is required if metric is throughput. Only return bonded tunnels that belong to this overlayId. When it is '0',return all physical tunnels; when it is not given, return all bonded and physical tunnels; otherwise, return bonded tunnels associated with the overlay id.
        metric (string, required): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_TUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if tunnelAlias is not None:
        query_params.append(f"tunnelAlias={tunnelAlias}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_application_performance(startTime, endTime, granularity, applicationNames, limit=None, nePks=None):
    """
    Get Application Performance time series stats data of appliances filter by certain query parameters.

    Endpoint: POST /stats/timeseries/applicationPerformance

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional)
        nePks (array, optional): An array of appliance ids in Orchestrator
        applicationNames (array, required): An array of monitored application names

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APPLICATIONPERFORMANCE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if applicationNames is not None:
        data["applicationNames"] = applicationNames

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_internet_breakout(nePk, startTime, endTime, granularity, overlayName=None, ifName=None, limit=None):
    """
    Get internet breakout time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/internetBreakout

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        overlayName (string, optional): Overlay Name.
        ifName (string, optional): Interface Name.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_INTERNETBREAKOUT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if overlayName is not None:
        query_params.append(f"overlayName={overlayName}")
    if ifName is not None:
        query_params.append(f"ifName={ifName}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_ipsla_time(nePk, configKey, startTime, endTime, granularity, target=None, limit=None):
    """
    Get IPSLA time series stats data of a single appliance filter by certain query parameters.

    Endpoint: GET /stats/timeseries/ipsla

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        configKey (string, required): Config Key in the format of 'type=$monitorType;tunnel-name=$tunnelName;src-port-label=$portLabel'. For example, type=ip-monitor;tunnel-name=Tunnel;src-port-label=25
        target (string, optional): Target url mentioned in the IPSLA monitor
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_IPSLA
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if configKey is not None:
        query_params.append(f"configKey={configKey}")
    if target is not None:
        query_params.append(f"target={target}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_tunnel_time(nePk, startTime, endTime, granularity, tunnelAlias, metric, limit=None, format=None, ip=None, overlay=None):
    """
    Get tunnel time series stats data of a single appliance filter by certain query parameters.

    This operation returns a JSON object containing COLUMN_DEF and DATA. COLUMN_DEF is an array containing the names indicating what corresponding number in data array means. NOTE: COLUMN_DEF and DATA values depends upon METRIC selected. Data objects of each appliance is an array of data arrays, each data array contains the stats for a particular timestamp. Each number is data array corresponds to a name in COLUMN_DEF.<br> <b> DATA object contains only values not keys.</b>

    Endpoint: GET /stats3/timeseries/tunnel

    Parameters:
        nePk (string, required): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        tunnelAlias (string, required): Filter for data which belongs to tunnel with name {tunnelAlias}
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key. Default value if false
        overlay (string, optional): Overlay is required if metric is throughput. Only return bonded tunnels that belong to this overlayId. When it is '0',return all physical tunnels; when it is not given, return all bonded and physical tunnels; otherwise, return bonded tunnels associated with the overlay id.
        metric (string, required): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.

    Expected Response Codes:
        200: COLUMN_DEF and DATA values depends upon METRIC selected

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_TIMESERIES_TUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if tunnelAlias is not None:
        query_params.append(f"tunnelAlias={tunnelAlias}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_timeseries_best(startTime, endTime, includeProbes, top=None, nePks=None, appExpressApplications=None):
    """
    Get timeseries best apdex link stats data filter by query parameters.

    Endpoint: POST /stats/timeseries/apdex

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        includeProbes (boolean, required): If true gets all the stats for all probes, else gets only the best path stats
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePks (array, optional): An array of appliance ids in Orchestrator
        appExpressApplications (array, optional): An array of monitored application names

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_APDEX
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if includeProbes is not None:
        query_params.append(f"includeProbes={includeProbes}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks
    if appExpressApplications is not None:
        data["appExpressApplications"] = appExpressApplications

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def get_traffic_behavioral(startTime, endTime, application, nePk=None, groupPk=None, limit=None, format=None, total=None, behavior=None, latest=None):
    """
    Returns Traffic Behavioral timeseries stats

    Endpoint: GET /stats/timeseries/trafficBehavioral

    Parameters:
        nePk (string, optional): Internal ID of the appliance to filter from
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        application (string, required): Filter for data for given application
        limit (integer, optional): Limit the number of stats entity retrieved. Default and maximum limits are both 10000.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        total (boolean, optional): Total
        behavior (string, optional): Behavior Type
        latest (integer, optional): Instead of providing {startTime} and {endTime}, using {latest} query parameter could provide you stats for, say latest 10 minutes. Unit is minute. Example: latest=10. Default is to use {startTime} and {endTime} but if {latest} is presented then {latest} takes priority.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_TIMESERIES_TRAFFICBEHAVIORAL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if application is not None:
        query_params.append(f"application={application}")
    if limit is not None:
        query_params.append(f"limit={limit}")
    if format is not None:
        query_params.append(f"format={format}")
    if total is not None:
        query_params.append(f"total={total}")
    if behavior is not None:
        query_params.append(f"behavior={behavior}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
