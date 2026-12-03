"""
REST API functions for aggregatestats

This module provides functions to interact with the Aggregatestats REST API endpoints.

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


def get_aggregate_application(startTime, endTime, nePk=None, application=None, top=None, groupPk=None, format=None, groupByNE=None, lastHour=None):
    """
    Get aggregate application stats data for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/application2

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        application (string, optional): Filter for data which belongs to application with name {application}
        top (integer, optional): Retrieve top 10 applications by throughput.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_APPLICATION
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if application is not None:
        query_params.append(f"application={application}")
    if top is not None:
        query_params.append(f"top={top}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_application(startTime, endTime, application=None, top=None, lastHour=None):
    """
    Get aggregate application stats data filter by query parameters

    Endpoint: POST /stats2/aggregate/application2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        application (string, optional): Filter for data which belongs to application with name {application}
        top (integer, optional): Retrieve top 10 applications by throughput.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_APPLICATION
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if application is not None:
        query_params.append(f"application={application}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_tunnel_availability(nePk, date, tunType, overlayId, granularity, tunnelName=None, labelId=None):
    """
    Get tunnel availability aggregate stats for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/availability/tunnel

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        tunType (number, required): Tunnel type should be 3 for services
        tunnelName (string, optional): Filter for data which belongs to tunnel with name {tunnelName}
        labelId (integer, optional): Label internal id
        overlayId (string, required): Use this API to get all the tunnels between a list of appliances. For all physical tunnels, set overlayId to 0. For all bonded tunnels, set overlayId to 'all'. For a specific overlay, you can set overlayId to the overlay ID
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_AVAILABILITY_TUNNEL
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if date is not None:
        query_params.append(f"date={date}")
    if tunType is not None:
        query_params.append(f"tunType={tunType}")
    if tunnelName is not None:
        query_params.append(f"tunnelName={tunnelName}")
    if labelId is not None:
        query_params.append(f"labelId={labelId}")
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_network_role(granularity, nePk, date, overlayId, isGroupByNe=None):
    """
    Get network role availability aggregate stats for all appliance in network

    Endpoint: GET /stats/aggregate/availability/networkRole

    Parameters:
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        overlayId (string, required): Use this API to get all the tunnels between a list of appliances. For all physical tunnels, set overlayId to 0. For all bonded tunnels, set overlayId to 'all'. For a specific overlay, you can set overlayId to the overlay ID
        isGroupByNe (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_AVAILABILITY_NETWORKROLE
    query_params = []
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if date is not None:
        query_params.append(f"date={date}")
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if isGroupByNe is not None:
        query_params.append(f"isGroupByNe={isGroupByNe}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_interface_availability(nePk, date, granularity):
    """
    Get interface availability aggregate stats for all appliance in network

    Endpoint: GET /stats/aggregate/availability/interface

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format.
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_AVAILABILITY_INTERFACE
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
def get_aggregated_stats(nePk, date, granularity):
    """
    Get aggregated stats of appliance reachability for the selected appliance in network

    Endpoint: GET /stats/aggregate/availability/appliance

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format.
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_AVAILABILITY_APPLIANCE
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
def get_tunnels_availability(nePk, date, overlayId, tunType, granularity):
    """
    Get tunnels availability for third party services

    Endpoint: GET /stats/aggregate/availability/tunnel/service

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        date (string, required): Date in YYYY-MM-DD format
        overlayId (string, required): Use this API to get all the tunnels between a list of appliances. For all physical tunnels, set overlayId to 0. For all bonded tunnels, set overlayId to 'all'. For a specific overlay, you can set overlayId to the overlay ID
        tunType (number, required): Tunnel type should be 3 for services
        granularity (string, required): Data granularity filter, where date is in YYYY-MM-DD format and for month (start of month in YYYY-MM-DD format like 2022-12-01).

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_AVAILABILITY_TUNNEL_SERVICE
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
def get_aggregate_wan(nePk, startTime, endTime, granularity, format=None, groupByNE=None):
    """
    Get aggregate Wan Optimization (i.e. boost) stats data for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/boost

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_BOOST
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_wan(startTime, endTime, granularity, format=None, groupByNE=None):
    """
    Get aggregate Wan Optimization (i.e. boost) stats data

    Endpoint: POST /stats/aggregate/boost

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_BOOST
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_dns(nePk, startTime, endTime, isSource=None, splitType=None, top=None, splitByNe=None, groupBy=None, groupBySubDomains=None):
    """
    Get aggregate dns stats data for a single appliance filter by query parameters.

    Endpoint: GET /stats/aggregate/dns

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether dns is from source or destination
        splitType (integer, optional): Filter data for a specific type, where 0 is for 'http', 1 is for 'https', 2 is for 'unassigned' and 3 is for 'others'
        top (integer, optional): No. of rows to return
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        groupBy (string, optional): Group the data based on this value. Default value is dns.
        groupBySubDomains (integer, optional): Group the data based on this value.Integer value represents number of sub-domains. Default value is 2.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_DNS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if splitType is not None:
        query_params.append(f"splitType={splitType}")
    if top is not None:
        query_params.append(f"top={top}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if groupBy is not None:
        query_params.append(f"groupBy={groupBy}")
    if groupBySubDomains is not None:
        query_params.append(f"groupBySubDomains={groupBySubDomains}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_dns(startTime, endTime, isSource=None, splitType=None, top=None, lastHour=None, splitByNe=None, groupBy=None, groupBySubDomains=None):
    """
    Get aggregate dns stats data filter by query parameters.

    Endpoint: POST /stats2/aggregate/dns

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether dns is from source or destination
        splitType (integer, optional): Filter data for a specific type, where 0 is for 'http', 1 is for 'https', 2 is for 'unassigned' and 3 is for 'others'
        top (integer, optional): No. of rows to return
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        groupBy (string, optional): Group the data based on this value. Default value is dns.
        groupBySubDomains (integer, optional): Group the data based on this value.Integer value represents number of sub-domains. Default value is 2.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_DNS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if splitType is not None:
        query_params.append(f"splitType={splitType}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if groupBy is not None:
        query_params.append(f"groupBy={groupBy}")
    if groupBySubDomains is not None:
        query_params.append(f"groupBySubDomains={groupBySubDomains}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_dscp(startTime, endTime, trafficType, granularity, nePk=None, trafficClass=None, dscp=None, ip=None, metric=None, top=None, format=None):
    """
    Get aggregate dscp stats data for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/dscp

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        trafficType (string, required): Filter for data for given traffic type
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, optional): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        dscp (integer, optional): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_DSCP
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_dscp(startTime, endTime, granularity, dscp=None, trafficType=None, ip=None, metric=None, top=None, format=None, groupByNE=None):
    """
    Get aggregate dscp stats data filter by query parameters

    Endpoint: POST /stats/aggregate/dscp

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        dscp (integer, optional): Filter for data which belongs to a certain flow type. Valid DSCP: 0 - 63
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_DSCP
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if dscp is not None:
        query_params.append(f"dscp={dscp}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_flow(startTime, endTime, granularity, nePk=None, trafficClass=None, flow=None, ip=None, format=None):
    """
    Get aggregate flow stats data for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/flow

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, optional): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        flow (string, optional): Filter for data which belongs to a certain flow type.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_FLOW
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if flow is not None:
        query_params.append(f"flow={flow}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_flow(startTime, endTime, granularity, flow=None, trafficType=None, ip=None, format=None, groupByNE=None):
    """
    Get aggregate flow stats data filter by query parameters

    Endpoint: POST /stats/aggregate/flow

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        flow (string, optional): Filter for data which belongs to a certain flow type.
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_FLOW
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if flow is not None:
        query_params.append(f"flow={flow}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_active_flow(top=None):
    """
    Get active flow counts by NE id

    Endpoint: POST /stats/aggregate/flow/active

    Parameters:
        top (integer, optional): No. of rows to return

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_FLOW_ACTIVE
    query_params = []
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_interface(startTime, endTime, granularity, overlay=None):
    """
    Get aggregate interface stats data

    Endpoint: POST /stats2/aggregate/interfaceOverlay

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_INTERFACE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_interface(startTime, endTime, granularity, trafficType, format=None):
    """
    Get aggregate interface stats data

    This operation is used to retrieve interface aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats3/aggregate/interface

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_AGGREGATE_INTERFACE
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_interface(startTime, endTime, granularity, interfaceName=None, overlay=None, format=None):
    """
    Get aggregate interface overlay transport stats data

    This operation is used to retrieve interface overlay transport aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/aggregate/interfaceOverlay

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        interfaceName (string, optional): Interface name you want to filter on.
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_INTERFACEOVERLAY
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if interfaceName is not None:
        query_params.append(f"interfaceName={interfaceName}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_jitter(startTime, endTime, granularity, ip=None, top=None, overlay=None, groupByNE=None, format=None):
    """
    Get aggregate jitter stats data filter by query parameters.

    Endpoint: POST /stats/aggregate/jitter

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        top (integer, optional): No. of rows to return
        overlay (string, optional): when it is 'all',return all bonded tunnels;when it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_JITTER
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_jitter(nePk, startTime, endTime, granularity, ip=None, groupPk=None, top=None, overlay=None, groupByNE=None, tunnelName=None, format=None):
    """
    Get aggregate jitter stats data filter by query parameters.

    Endpoint: GET /stats/aggregate/jitter

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        top (integer, optional): Restrict Applications for each behavior category to Top N
        overlay (string, optional): when it is 'all',return all bonded tunnels;when it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        tunnelName (string, optional): Filter for data which belongs to tunnel with name {tunnelName}
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_JITTER
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if tunnelName is not None:
        query_params.append(f"tunnelName={tunnelName}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_aggregate_mean(nePk, startTime, endTime, granularity, tunnelName=None, top=None, overlay=None, format=None, groupByNE=None):
    """
    Get aggregate Mean Opinion Score stats data

    Endpoint: GET /stats/aggregate/mos

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        tunnelName (string, optional): Filter for data which belongs to tunnel with name {tunnelName}
        top (integer, optional): Indicate top x items
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_MOS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if tunnelName is not None:
        query_params.append(f"tunnelName={tunnelName}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_mean(startTime, endTime, granularity, top=None, overlay=None, groupByNE=None):
    """
    Get aggregate Mean Opinion Score stats data

    Endpoint: POST /stats2/aggregate/mos

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): Indicate top x items
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_MOS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_ports(startTime, endTime, nePk=None, isSource=None, isKnown=None, protocol=None, port=None, top=None, splitByNe=None, lastHour=None):
    """
    Get aggregate ports stats data filter by query parameters.

    Endpoint: GET /stats/aggregate/ports

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether port is from source or destination
        isKnown (integer, optional): Integer value representing whether port is assigned to a application(1) or not(0)
        protocol (integer, optional): Integer value representing whether protocol used by port
        port (integer, optional): Integer value representing whether port number
        top (integer, optional): No. of rows to return
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_PORTS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if isKnown is not None:
        query_params.append(f"isKnown={isKnown}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if port is not None:
        query_params.append(f"port={port}")
    if top is not None:
        query_params.append(f"top={top}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_ports(startTime, endTime, isSource=None, isKnown=None, protocol=None, port=None, top=None, splitByNe=None, lastHour=None):
    """
    Get aggregate ports stats data filter by query parameters.

    Endpoint: POST /stats2/aggregate/ports

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether dns is from source or destination
        isKnown (integer, optional): Integer value representing whether port is assigned to a application(1) or not(0)
        protocol (integer, optional): Integer value representing whether protocol used by port
        port (integer, optional): Integer value representing whether port number
        top (integer, optional): No. of rows to return
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_PORTS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if isKnown is not None:
        query_params.append(f"isKnown={isKnown}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if port is not None:
        query_params.append(f"port={port}")
    if top is not None:
        query_params.append(f"top={top}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_security(nePk, startTime, endTime, granularity, fromZone, toZone, top=None, format=None, groupByNE=None):
    """
    Get aggregate security policy stats data

    Endpoint: GET /stats/aggregate/securityPolicy

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        fromZone (string, required): Filter for data which come from the zone indicated by this zone internal ID
        toZone (string, required): Filter for data which go to the zone indicated by this zone internal ID
        top (integer, optional): Indicate top x items
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv, and the response data format would be different if this field is provided
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_SECURITYPOLICY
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
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_security(startTime, endTime, granularity, top=None, format=None, groupByNE=None):
    """
    Get aggregate security policy stats data

    Endpoint: POST /stats/aggregate/securityPolicy

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): Indicate top x items
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv, and the response data format would be different if this field is provided
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_SECURITYPOLICY
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_toptalkers(nePk, startTime, endTime, sourceIp=None):
    """
    Get aggregate topTalkers stats data for a single appliance filter by query parameters.

    Endpoint: GET /stats/aggregate/topTalkers/split

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        sourceIp (string, optional): Source IP address

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if sourceIp is not None:
        query_params.append(f"sourceIp={sourceIp}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_toptalkers(startTime, endTime, sourceIp, top):
    """
    Get aggregate topTalkers stats data filter by query parameters.

    Endpoint: POST /stats/aggregate/topTalkers/destinations

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        sourceIp (string, required): Source IP address
        top (integer, required): Return top x matches

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if sourceIp is not None:
        query_params.append(f"sourceIp={sourceIp}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_toptalkers(nePk, startTime, endTime, sourceIp=None):
    """
    Get aggregate topTalkers stats data for a single appliance filter by query parameters.

    This operation is used to retrieve topTalkers aggregate stats for a single appliance. Depend on what query parameters are provided. The response format may look different.

    Endpoint: GET /stats/aggregate/topTalkers/split

    Parameters:
        nePk (string, required): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        sourceIp (string, optional): Source IP address

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TOPTALKERS_SPLIT
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if sourceIp is not None:
        query_params.append(f"sourceIp={sourceIp}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_aggregate_traffic(startTime, endTime, nePk=None, behavioralCate=None, application=None, top=None, groupByNE=None, groupPk=None, isAggregated=None, lastHour=None):
    """
    Get aggregate Traffic Behavioral stats data filter by query parameters

    Endpoint: GET /stats/aggregate/trafficBehavior

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Start time ( epoch time in seconds ) of time range that stats are requested for
        endTime (integer, required): End time ( epoch time in seconds ) of time range that stats are requested for
        behavioralCate (string, optional): Filter for data which belongs to behavioral Category with name { behavioral_category }
        application (string, optional): Filter for data which belongs to application with name {application}
        top (integer, optional): Restrict Applications for each behavior category to Top N
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        isAggregated (boolean, optional): Get (aggregate) Traffic Behavioral stats data
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TRAFFICBEHAVIOR
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if behavioralCate is not None:
        query_params.append(f"behavioralCate={behavioralCate}")
    if application is not None:
        query_params.append(f"application={application}")
    if top is not None:
        query_params.append(f"top={top}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if groupPk is not None:
        query_params.append(f"groupPk={groupPk}")
    if isAggregated is not None:
        query_params.append(f"isAggregated={isAggregated}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_traffic(startTime, endTime, granularity, trafficClass=None, trafficType=None, ip=None, metric=None, top=None, format=None, groupByNE=None):
    """
    Get aggregate Traffic Behavioral stats data for a single appliance filter by query parameters

    Endpoint: POST /stats/aggregate/trafficClass

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, optional): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TRAFFICBEHAVIOR
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_aggregate_trafficclass(startTime, endTime, granularity, nePk=None, groupByNE=None, trafficClass=None, trafficType=None, ip=None, metric=None, top=None, format=None):
    """
    Get aggregate trafficClass stats data for a single appliance filter by query parameters

    Endpoint: GET /stats/aggregate/trafficClass

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, optional): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TRAFFICCLASS
    query_params = []
    if nePk is not None:
        query_params.append(f"nePk={nePk}")
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_traffic(startTime, endTime, granularity, trafficClass=None, trafficType=None, ip=None, metric=None, top=None, format=None, groupByNE=None):
    """
    Get aggregate traffic class stats data filter by query parameters

    This operation is used to retrieve traffic class aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/aggregate/trafficClass

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficClass (integer, optional): Filter for data which belongs to trafficClass by integer value {trafficClass} 1 - 10
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TRAFFICCLASS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficClass is not None:
        query_params.append(f"trafficClass={trafficClass}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def get_aggregate_tunnel(startTime, endTime, granularity, nePk=None, groupPk=None, tunnelName=None, ip=None, metric=None, top=None, overlay=None, format=None, groupByNE=None):
    """
    Get aggregate tunnel stats data for a single appliance filter by query parameters.

    Endpoint: GET /stats/aggregate/tunnel

    Parameters:
        nePk (string, optional): Appliance internal id to filter from.
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        groupPk (string, optional): Internal group ID of a group for which you want to retrieve stats
        tunnelName (string, optional): Filter for data which belongs to tunnel with name {tunnelName}
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        overlay (string, optional): when it is 'all',return all bonded tunnels;when it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        format (string, optional): The only format other than JSON we support currently is CSV, so format=csv.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TUNNEL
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
    if tunnelName is not None:
        query_params.append(f"tunnelName={tunnelName}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if format is not None:
        query_params.append(f"format={format}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def add_aggregate_tunnel(nePks, timestamp=None):
    """
    Get aggregate tunnel stats data filter by query parameters.

    Endpoint: POST /stats2/aggregate/apdex

    Parameters:
        timestamp (integer, optional): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        nePks (array, required): Array of appliance primary keys. Eg: Appliance primary key looks like "1.NE"

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TUNNEL
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_aggregate_application(startTime, endTime, granularity, application=None, trafficType=None, ip=None, metric=None, top=None):
    """
    Get aggregate application stats data filter by query parameters

    This operation is used to retrieve application aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/application

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        application (string, optional): Filter for data which belongs to application with name {application}
        trafficType (string, optional): Filter for data for given traffic type
        ip (boolean, optional): Using IP as key for grouping stats instead of using internal appliance id as key.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_APPLICATION
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if application is not None:
        query_params.append(f"application={application}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if ip is not None:
        query_params.append(f"ip={ip}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_application(startTime, endTime, application=None, top=None, lastHour=None):
    """
    Get aggregate application stats data filter by query parameters

    This operation is used to retrieve application aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/application2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        application (string, optional): Filter for data which belongs to application with name {application}
        top (integer, optional): Retrieve top 10 applications by throughput.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_APPLICATION2
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if application is not None:
        query_params.append(f"application={application}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_user(startTime, endTime, user, groupByNE=None, top=None, lastHour=None):
    """
    Get aggregate user stats data filter by query parameters

    Endpoint: POST /stats/aggregate/user2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        user (string, required): user of the action
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        top (integer, optional): Retrieve top 10 users by throughput.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if user is not None:
        query_params.append(f"user={user}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_user(startTime, endTime, user, groupByNE=None, top=None, lastHour=None):
    """
    Get aggregate user stats data filter by query parameters

    This operation is used to retrieve user aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/aggregate/user2

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        user (string, required): user of the action
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.
        top (integer, optional): Retrieve top 10 users by throughput.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_USER2
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if user is not None:
        query_params.append(f"user={user}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_dns(startTime, endTime, isSource=None, splitType=None, top=None, lastHour=None, splitByNe=None, groupBy=None, groupBySubDomains=None):
    """
    Get aggregate dns stats data filter by query parameters.

    This operation is used to retrieve dns aggregate stats and it's identical to the GET operation on this URL except that you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/dns

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether dns is from source or destination
        splitType (integer, optional): Filter data for a specific type, where 0 is for 'http', 1 is for 'https', 2 is for 'unassigned' and 3 is for 'others'
        top (integer, optional): No. of rows to return
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        groupBy (string, optional): Group the data based on this value. Default value is dns.
        groupBySubDomains (integer, optional): Group the data based on this value.Integer value represents number of sub-domains. Default value is 2.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_DNS2
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if splitType is not None:
        query_params.append(f"splitType={splitType}")
    if top is not None:
        query_params.append(f"top={top}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if groupBy is not None:
        query_params.append(f"groupBy={groupBy}")
    if groupBySubDomains is not None:
        query_params.append(f"groupBySubDomains={groupBySubDomains}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_interface(startTime, endTime, granularity, overlay=None):
    """
    Get aggregate interface overlay transport stats data

    This operation is used to retrieve interface overlay transport aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/interfaceOverlay

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_INTERFACEOVERLAY
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_ip(startTime, endTime, granularity, nePks):
    """
    Get aggregate IP SLA statistics for monitoring probes across multiple appliances

    Endpoint: POST /stats2/aggregate/ipsla

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        nePks (array, required): Array of appliance primary keys to retrieve IP SLA stats for

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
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
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_aggregate_mean(startTime, endTime, granularity, top=None, overlay=None, groupByNE=None):
    """
    Get aggregate Mean Opinion Score stats data

    This operation is used to retrieve mos aggregate stats. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/mos

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): Indicate top x items
        overlay (string, optional): When it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_MOS2
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_overlay(startTime, endTime, granularity):
    """
    Get aggregate overlay bandwidth stats data filter by query parameters

    Endpoint: POST /stats2/aggregate/overlays/bandwidth

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_ports(startTime, endTime, isSource=None, isKnown=None, protocol=None, port=None, top=None, splitByNe=None, lastHour=None):
    """
    Get aggregate ports stats data filter by query parameters.

    This operation is used to retrieve ports aggregate stats and it's identical to the GET operation on this URL except that you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/ports

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        isSource (integer, optional): Integer value representing whether dns is from source or destination
        isKnown (integer, optional): Integer value representing whether port is assigned to a application(1) or not(0)
        protocol (integer, optional): Integer value representing whether protocol used by port
        port (integer, optional): Integer value representing whether port number
        top (integer, optional): No. of rows to return
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_PORTS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if isSource is not None:
        query_params.append(f"isSource={isSource}")
    if isKnown is not None:
        query_params.append(f"isKnown={isKnown}")
    if protocol is not None:
        query_params.append(f"protocol={protocol}")
    if port is not None:
        query_params.append(f"port={port}")
    if top is not None:
        query_params.append(f"top={top}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_shaper(startTime, endTime, granularity, direction, top=None):
    """
    Get aggregate shaper stats data

    Endpoint: POST /stats2/aggregate/shaper

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        direction (integer, required): 0 - Outbound/1 - Inbound
        top (integer, optional): No. of rows to return

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if direction is not None:
        query_params.append(f"direction={direction}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_toptalkers(startTime, endTime, top=None, splitByNe=None, lastHour=None):
    """
    Get aggregate topTalkers stats data filter by query parameters.

    This operation is used to retrieve topTalkers aggregate stats and it's identical to the GET operation on this URL except that you need to pass a request body containing appliance ids that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/topTalkers

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        top (integer, optional): No. of rows to return
        splitByNe (boolean, optional): Boolean value indicating whether you want to split aggregate stats by appliance, if true is provided, there will be an extra level of key inside each stats object indicating what appliance the inner stats object belongs to. Default value is null.
        lastHour (boolean, optional): Boolean value representing whether to fetch data one hour behind from last hour if data is not found in last hour time range

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_TOPTALKERS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if top is not None:
        query_params.append(f"top={top}")
    if splitByNe is not None:
        query_params.append(f"splitByNe={splitByNe}")
    if lastHour is not None:
        query_params.append(f"lastHour={lastHour}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_tunnel(startTime, endTime, granularity, metric=None, top=None, overlay=None, groupByNE=None):
    """
    Get aggregate tunnel stats data filter by query parameters.

    This operation is used to retrieve tunnel aggregate stats, you need to pass a request body containing appliance ids and tunnel ids (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/tunnel

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        metric (string, optional): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        overlay (string, optional): when it is 'all',return all bonded tunnels;when it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_TUNNEL
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_tunnel(startTime, endTime, granularity, metric, top=None, overlay=None, groupByNE=None):
    """
    Get aggregate tunnel stats data filter by query parameters.

    This operation is used to retrieve tunnel aggregate stats, you need to pass a request body containing appliance ids and tunnel ids (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats3/aggregate/tunnel

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        metric (string, required): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        overlay (string, optional): when it is 'all',return all bonded tunnels;when it is '0',return all physical tunnels;when it is not given,return all bonded and physical tunnels;otherwise,return bonded tunnels associated with the overlay id.
        groupByNE (boolean, optional): Boolean value indicating whether you want to group aggregate stats by appliance, if true is provided, there will be an extra level of key inside each tunnel stats object indicating what appliance the inner stats object belongs to. Default value is true.

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS3_AGGREGATE_TUNNEL
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if overlay is not None:
        query_params.append(f"overlay={overlay}")
    if groupByNE is not None:
        query_params.append(f"groupByNE={groupByNE}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_appliance(startTime, endTime, granularity, trafficType, metric, top=None):
    """
    Get aggregate appliance stats data filter by query parameters.

    Endpoint: POST /stats3/aggregate/appliance

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        trafficType (string, required): Filter for data for given traffic type
        metric (string, required): If this query parameter is given, we aggregate stats in a way that we sort stats by this {metric}. This query parameter could also be used with {top} query parameters to limit how many items we want to retrieve.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if granularity is not None:
        query_params.append(f"granularity={granularity}")
    if trafficType is not None:
        query_params.append(f"trafficType={trafficType}")
    if metric is not None:
        query_params.append(f"metric={metric}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def add_aggregate_tunnel(startTime, endTime, granularity, nePks, top=None):
    """
    Get aggregate tunnel stats data filter by query parameters.

    This operation is used to retrieve tunnel aggregate stats, you need to pass a request body containing appliance ids and tunnel ids (optional) that you want to filter on to it. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats2/aggregate/applicationPerformance

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of EPOCH time indicating the ending time boundary of data time range
        granularity (string, required): Data granularity filtering whether data is minutely data, hourly data or daily data.
        top (integer, optional): This parameter should be provided together with {metric} as this query parameter is used to indicate top x items of a metric. Example, if metric=throughput&top=10 is provided, you're saying you want to retrieve top 10 tunnels by throughput.
        nePks (array, required): Array of appliance primary keys. Eg: Appliance primary key looks like "1.NE"

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_APPLICATIONPERFORMANCE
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

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_tunnel(nePks, timestamp=None):
    """
    Get aggregate tunnel stats data filter by query parameters.

    This operation is used to retrieve apdex summary stats.

    Endpoint: POST /stats2/aggregate/apdex

    Parameters:
        timestamp (integer, optional): Long(Signed 64 bits) value of EPOCH time indicating the starting time boundary of data time range
        nePks (array, required): Array of appliance primary keys. Eg: Appliance primary key looks like "1.NE"

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS2_AGGREGATE_APDEX
    query_params = []
    if timestamp is not None:
        query_params.append(f"timestamp={timestamp}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if nePks is not None:
        data["nePks"] = nePks

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_aggregate_toptalkers(startTime, endTime, sourceIp, top):
    """
    Get aggregate topTalkers destination stats data.

    This operation is used to retrieve topTalkers aggregate stats for a single appliance. Depend on what query parameters are provided. The response format may look different.

    Endpoint: POST /stats/aggregate/topTalkers/destinations

    Parameters:
        startTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the starting time boundary of data time range
        endTime (integer, required): Long(Signed 64 bits) value of seconds since EPOCH time indicating the ending time boundary of data time range
        sourceIp (string, required): Source IP address
        top (integer, required): Return top x matches

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATS_AGGREGATE_TOPTALKERS_DESTINATIONS
    query_params = []
    if startTime is not None:
        query_params.append(f"startTime={startTime}")
    if endTime is not None:
        query_params.append(f"endTime={endTime}")
    if sourceIp is not None:
        query_params.append(f"sourceIp={sourceIp}")
    if top is not None:
        query_params.append(f"top={top}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    # Expected success codes: 200
    return response

