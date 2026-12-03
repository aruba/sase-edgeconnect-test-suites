"""
REST API functions for scheduledjobs2

This module provides functions to interact with the Scheduledjobs2 REST API endpoints.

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


def get_all_scheduled_jobs(id=None, currentlyRunningJob=None, jobCategory=None, jobType=None):
    """
    Get all the scheduled jobs in Orchestrator

    Return all the scheduled jobs. <p><b>&quot;Minute schedule - Every minute starting at effectiveTime(in epoch sec )&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;minutes&quot;: 1<br /> }<br /> },</p> <br /> <p><b>&quot;Hourly Schedule - every seven hours starting from effectiveTime&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;hourly&quot;: 7<br /> }<br /> },</p><br /><p><b>&quot;Daily Schedule - every weekday at 2:03 am&quot;<br />&quot;</b>schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431968786,<br /> &quot;endTime&quot;: 1494435986,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyWeekDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Daily Schedule - every day at 2:03 am&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Weekly Schedule - every sun, mon, tue and sat at 1:03 am. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;weekly&quot;: {<br /> &quot;daysOfTheWeek&quot;: [1,2,3,7],<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 1,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - every 2nd day of every 3 months at 12:06 pm. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type3&quot;: {<br /> &quot;day&quot;: 2,<br /> &quot;everyXMonths&quot;: 3<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First Tue of every 4 months at 12:06 pm. Rank - 1,2,3,4 dayOfTheWeek - 1 (Sun), 2(Mon)...7(Sat)&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type4&quot; : {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 3,<br /> &quot;everyXMonths&quot;: 4<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type1&quot; : {<br /> &quot;firstDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - Last day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type2&quot; : {<br /> &quot;lastDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - Jan 2nd every year at 12:02 pm. month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type1&quot;: {<br /> &quot;month&quot;: 1,<br /> &quot;day&quot;: 2 <br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - 1st Monday of Jan every year at 12:02 pm. rank - 1,2,3,4 dayOfTheWeek - 1(Sun), 2(Mon)... 7(Sat) month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type2: {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 2<br /> &quot;month&quot;: 1<br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Run now job schedule&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;runNow&quot;: true<br /> }</p>

    Endpoint: GET /gms/job

    Parameters:
        id (integer, optional): Job id
        currentlyRunningJob (boolean, optional): If set to true, return all currently running job details
        jobCategory (integer, optional): Filter currently running jobs by job category. Identifies the type of job. <br />1 = TestJob,<br /> 2 = Orchestrator Report, <br />3 = Orchestrator Backup, <br />4 = Appliance Reboot/Shutdown, <br />5 = Appliance QOS Scheduling, <br />6 = IPsec Pre-shared Key Rotation, <br />7 = ikeless Seed Rotation, <br />8 = Auto MTU Discover,<br />10 = Azure Get Data
        jobType (integer, optional): Filter currently running jobs by job type.<br />1 = User defined job and <br />2 = System job

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if currentlyRunningJob is not None:
        query_params.append(f"currentlyRunningJob={currentlyRunningJob}")
    if jobCategory is not None:
        query_params.append(f"jobCategory={jobCategory}")
    if jobType is not None:
        query_params.append(f"jobType={jobType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_schedule_new(job_category, config, schedule, description=None, enabled=True, target_appliance=None):
    """
    Schedule a new job in Orchestrator

    <p><b>&quot;Job category for Orchestrator jobs. &quot;</b><br />2 - Orchestrator Report,<br />3 - Orchestrator Backup,<br />4 - Appliance Reboot or Shutdown,<br />5 - Appliance QOS Scheduling,<br />8 - Auto MTU Discover;</p><br /><p><b>&quot;Sample POST&quot;</b><br />{<br /> &quot;jobCategory&quot;: 2, <br /> &quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;minutes&quot;: 1<br /> }<br /> }, <br /> &quot;config&quot;: {&quot;a&quot;: 1}, <br /> &quot;description&quot;: &quot;minute schedule&quot;, <br /> &quot;targetAppliance&quot;: {<br /> &quot;groupPks&quot; : [&quot;1.Network&quot;, &quot;2.Network&quot;],<br /> &quot;nePks&quot;: [&quot;1.NE&quot;, &quot;2.NE&quot;]<br /> }<br />}</p>

    Endpoint: POST /gms/job

    Parameters:
        job_category (integer, required): Job category (2=Report, 3=Backup, 4=Reboot/Shutdown, 5=QOS, 8=MTU)
        config (dict, required): Job-specific configuration
        schedule (dict, required): Schedule configuration with effectiveTime and recurrence
        description (string, optional): Job description
        enabled (boolean, optional): Whether job is enabled (default: True)
        target_appliance (dict, optional): Target appliances {groupPks: [], nePks: []}

    Request Body Schema:
        {
            \"jobCategory\": integer (required),
            \"config\": object (required),
            \"schedule\": {
                \"effectiveTime\": integer (required),
                \"recurrence\": object (required)
            },
            \"description\": string (optional),
            \"enabled\": boolean (optional),
            \"targetAppliance\": {
                \"groupPks\": array of strings (optional),
                \"nePks\": array of strings (optional)
            }
        }

    Example:
        add_schedule_new(
            job_category=2,
            config={\"reportType\": \"usage\"},
            schedule={
                \"effectiveTime\": 1431323520,
                \"recurrence\": {\"minutes\": 60}
            },
            description=\"Hourly usage report\",
            target_appliance={
                \"groupPks\": [\"1.Network\"],
                \"nePks\": [\"1.NE\", \"2.NE\"]
            }
        )

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB
    
    data = {
        \"jobCategory\": job_category,
        \"config\": config,
        \"schedule\": schedule
    }
    
    if description is not None:
        data[\"description\"] = description
    if enabled is not None:
        data[\"enabled\"] = enabled
    if target_appliance is not None:
        data[\"targetAppliance\"] = target_appliance
    
    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def deletes_schedule(id):
    """
    Deletes a schedule job

    Endpoint: DELETE /gms/job

    Parameters:
        id (integer, required): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_scheduled_job(id, config, description, enabled, jobCategory, schedule, targetAppliance=None):
    """
    Modify a scheduled job.

    Endpoint: PUT /gms/job

    Parameters:
        id (integer, required): The id of the job.
        config (string, required): Job configuration
        description (string, required): Job description
        enabled (boolean, required): The job is enabled or disabled
        jobCategory (string, required): Identifies the type of job.
        schedule (string, required): Schedule of this job
        targetAppliance (object, optional)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if query_params:
        url += "?" + "&".join(query_params)

    data = {}
    if config is not None:
        data["config"] = config
    if description is not None:
        data["description"] = description
    if enabled is not None:
        data["enabled"] = enabled
    if jobCategory is not None:
        data["jobCategory"] = jobCategory
    if schedule is not None:
        data["schedule"] = schedule
    if targetAppliance is not None:
        data["targetAppliance"] = targetAppliance

    response = putGmsRestSession(url, data)
    
    # Validate response
    return response
def get_all_scheduled_jobs():
    """
    Get all Scheduled Jobs in Quartz

    Get all Scheduled Jobs in Quartz

    Endpoint: GET /gms/job/debug

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB_DEBUG
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_all_historical_jobs(id=None, lastXDays=None, scheduleId=None, latest=None):
    """
    Get the historical jobs by parameter. If all parameter is empty. Get 1000 latest historical jobs entities.

    Endpoint: GET /gms/job/historical

    Parameters:
        id (integer, optional): get historical Jobs by job id
        lastXDays (integer, optional): Jobs ended in last x days, Can combine use with scheduleId
        scheduleId (integer, optional): get historical Jobs by scheduleId
        latest (integer, optional): get latest historical Job, Can combine use with scheduleId

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB_HISTORICAL
    query_params = []
    if id is not None:
        query_params.append(f"id={id}")
    if lastXDays is not None:
        query_params.append(f"lastXDays={lastXDays}")
    if scheduleId is not None:
        query_params.append(f"scheduleId={scheduleId}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_report_view():
    """
    Get the report view port.

    Endpoint: GET /gms/job/reportViewport

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB_REPORTVIEWPORT
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def update_report_view(Appliance Bandwidth, Appliance CPU Usage, Appliance Flow Counts, Appliance Flow Trends, Appliance Packet Counts, Application Bandwidth, Application Pie Charts, Application BW Trends, Appliance BW Trends, Boost, Countries, DRC Bandwidth trends, DSCP Bandwidth, DSCP Pie Charts, DSCP BW Trends, Domains, Health Map, Interface BW Trends, Interface Summary, Jitter, Jitter Trends, Latency, Latency Trends, Loss, Loss Trends, MOS, MOS Trends, Out of Order Packets, Out of Order Packets Trends, Ports, Shaper Trends, Top Talkers, Traffic Class Bandwidth, Traffic Class Pie Charts, Tunnel Bandwidth, Tunnel Bandwidth Pie Charts, Tunnel BW Trends, Tunnel Flow Counts, Tunnel Packet Counts):
    """
    Update the report view port.

    Endpoint: POST /gms/job/reportViewport

    Parameters:
        Appliance Bandwidth (object, required)
        Appliance CPU Usage (object, required)
        Appliance Flow Counts (object, required)
        Appliance Flow Trends (object, required)
        Appliance Packet Counts (object, required)
        Application Bandwidth (object, required)
        Application Pie Charts (object, required)
        Application BW Trends (object, required)
        Appliance BW Trends (object, required)
        Boost (object, required)
        Countries (object, required)
        DRC Bandwidth trends (object, required)
        DSCP Bandwidth (object, required)
        DSCP Pie Charts (object, required)
        DSCP BW Trends (object, required)
        Domains (object, required)
        Health Map (object, required)
        Interface BW Trends (object, required)
        Interface Summary (object, required)
        Jitter (object, required)
        Jitter Trends (object, required)
        Latency (object, required)
        Latency Trends (object, required)
        Loss (object, required)
        Loss Trends (object, required)
        MOS (object, required)
        MOS Trends (object, required)
        Out of Order Packets (object, required)
        Out of Order Packets Trends (object, required)
        Ports (object, required)
        Shaper Trends (object, required)
        Top Talkers (object, required)
        Traffic Class Bandwidth (object, required)
        Traffic Class Pie Charts (object, required)
        Tunnel Bandwidth (object, required)
        Tunnel Bandwidth Pie Charts (object, required)
        Tunnel BW Trends (object, required)
        Tunnel Flow Counts (object, required)
        Tunnel Packet Counts (object, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB_REPORTVIEWPORT
    data = {}
    if Appliance Bandwidth is not None:
        data["Appliance Bandwidth"] = Appliance Bandwidth
    if Appliance CPU Usage is not None:
        data["Appliance CPU Usage"] = Appliance CPU Usage
    if Appliance Flow Counts is not None:
        data["Appliance Flow Counts"] = Appliance Flow Counts
    if Appliance Flow Trends is not None:
        data["Appliance Flow Trends"] = Appliance Flow Trends
    if Appliance Packet Counts is not None:
        data["Appliance Packet Counts"] = Appliance Packet Counts
    if Application Bandwidth is not None:
        data["Application Bandwidth"] = Application Bandwidth
    if Application Pie Charts is not None:
        data["Application Pie Charts"] = Application Pie Charts
    if Application BW Trends is not None:
        data["Application BW Trends"] = Application BW Trends
    if Appliance BW Trends is not None:
        data["Appliance BW Trends"] = Appliance BW Trends
    if Boost is not None:
        data["Boost"] = Boost
    if Countries is not None:
        data["Countries"] = Countries
    if DRC Bandwidth trends is not None:
        data["DRC Bandwidth trends"] = DRC Bandwidth trends
    if DSCP Bandwidth is not None:
        data["DSCP Bandwidth"] = DSCP Bandwidth
    if DSCP Pie Charts is not None:
        data["DSCP Pie Charts"] = DSCP Pie Charts
    if DSCP BW Trends is not None:
        data["DSCP BW Trends"] = DSCP BW Trends
    if Domains is not None:
        data["Domains"] = Domains
    if Health Map is not None:
        data["Health Map"] = Health Map
    if Interface BW Trends is not None:
        data["Interface BW Trends"] = Interface BW Trends
    if Interface Summary is not None:
        data["Interface Summary"] = Interface Summary
    if Jitter is not None:
        data["Jitter"] = Jitter
    if Jitter Trends is not None:
        data["Jitter Trends"] = Jitter Trends
    if Latency is not None:
        data["Latency"] = Latency
    if Latency Trends is not None:
        data["Latency Trends"] = Latency Trends
    if Loss is not None:
        data["Loss"] = Loss
    if Loss Trends is not None:
        data["Loss Trends"] = Loss Trends
    if MOS is not None:
        data["MOS"] = MOS
    if MOS Trends is not None:
        data["MOS Trends"] = MOS Trends
    if Out of Order Packets is not None:
        data["Out of Order Packets"] = Out of Order Packets
    if Out of Order Packets Trends is not None:
        data["Out of Order Packets Trends"] = Out of Order Packets Trends
    if Ports is not None:
        data["Ports"] = Ports
    if Shaper Trends is not None:
        data["Shaper Trends"] = Shaper Trends
    if Top Talkers is not None:
        data["Top Talkers"] = Top Talkers
    if Traffic Class Bandwidth is not None:
        data["Traffic Class Bandwidth"] = Traffic Class Bandwidth
    if Traffic Class Pie Charts is not None:
        data["Traffic Class Pie Charts"] = Traffic Class Pie Charts
    if Tunnel Bandwidth is not None:
        data["Tunnel Bandwidth"] = Tunnel Bandwidth
    if Tunnel Bandwidth Pie Charts is not None:
        data["Tunnel Bandwidth Pie Charts"] = Tunnel Bandwidth Pie Charts
    if Tunnel BW Trends is not None:
        data["Tunnel BW Trends"] = Tunnel BW Trends
    if Tunnel Flow Counts is not None:
        data["Tunnel Flow Counts"] = Tunnel Flow Counts
    if Tunnel Packet Counts is not None:
        data["Tunnel Packet Counts"] = Tunnel Packet Counts

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def add_stop_scheduled(jobId):
    """
    Stop a scheduled job

    Endpoint: POST /gms/job/stop

    Parameters:
        jobId (string, required)

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_JOB_STOP
    query_params = []
    if jobId is not None:
        query_params.append(f"jobId={jobId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = postGmsRestSession(url, {})
    
    # Validate response
    return response
def get_all_historical_stats(lastXDays=None, scheduleId=None, latest=None, from=None, to=None, jobCategory=None):
    """
    Get the historical stats collector jobs by parameter. If all parameter is empty. Get 1000 latest historical jobs entities.

    Endpoint: GET /statsCollector/job/historical

    Parameters:
        lastXDays (integer, optional): Jobs ended in last x days, Can combine use with scheduleId
        scheduleId (integer, optional): get historical Jobs by scheduleId
        latest (integer, optional): get latest historical Job, Can combine use with scheduleId
        from (string, optional): get list of historical jobs from the specified start time
        to (string, optional): get list of historical jobs from the specified end time
        jobCategory (integer, optional): get latest historical job by job category

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_JOB_HISTORICAL
    query_params = []
    if lastXDays is not None:
        query_params.append(f"lastXDays={lastXDays}")
    if scheduleId is not None:
        query_params.append(f"scheduleId={scheduleId}")
    if latest is not None:
        query_params.append(f"latest={latest}")
    if from is not None:
        query_params.append(f"from={from}")
    if to is not None:
        query_params.append(f"to={to}")
    if jobCategory is not None:
        query_params.append(f"jobCategory={jobCategory}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def get_all_scheduled_jobs(currentlyRunningJob=None, jobCategory=None, jobType=None):
    """
    Get all the scheduled jobs in stats collector

    Return all the scheduled jobs. <p><b>&quot;Minute schedule - Every minute starting at effectiveTime(in epoch sec )&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;minutes&quot;: 1<br /> }<br /> },</p> <br /> <p><b>&quot;Hourly Schedule - every seven hours starting from effectiveTime&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;hourly&quot;: 7<br /> }<br /> },</p><br /><p><b>&quot;Daily Schedule - every weekday at 2:03 am&quot;<br />&quot;</b>schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431968786,<br /> &quot;endTime&quot;: 1494435986,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyWeekDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Daily Schedule - every day at 2:03 am&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;daily&quot; : {<br /> &quot;everyDay&quot; : true,<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 2,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Weekly Schedule - every sun, mon, tue and sat at 1:03 am. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;weekly&quot;: {<br /> &quot;daysOfTheWeek&quot;: [1,2,3,7],<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 1,<br /> &quot;minute&quot;: 3<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - every 2nd day of every 3 months at 12:06 pm. Timezone offset if the client offset&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type3&quot;: {<br /> &quot;day&quot;: 2,<br /> &quot;everyXMonths&quot;: 3<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First Tue of every 4 months at 12:06 pm. Rank - 1,2,3,4 dayOfTheWeek - 1 (Sun), 2(Mon)...7(Sat)&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type4&quot; : {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 3,<br /> &quot;everyXMonths&quot;: 4<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 6<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-08:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - First day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type1&quot; : {<br /> &quot;firstDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Monthly Schedule - Last day of every month at 12:00 pm&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;effectiveTime&quot;: 1431323520,<br /> &quot;recurrence&quot;: {<br /> &quot;monthly&quot;: {<br /> &quot;type2&quot; : {<br /> &quot;lastDayOfEveryMonth&quot;: true<br /> },<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 0<br /> }<br /> }<br /> },<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - Jan 2nd every year at 12:02 pm. month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type1&quot;: {<br /> &quot;month&quot;: 1,<br /> &quot;day&quot;: 2 <br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Yearly Schedule - 1st Monday of Jan every year at 12:02 pm. rank - 1,2,3,4 dayOfTheWeek - 1(Sun), 2(Mon)... 7(Sat) month - 1(Jan), 2(Feb)...&quot;</b><br />&quot;schedule&quot;: {<br />{<br />{<br /> &quot;effectiveTime&quot;: 12234343,<br /> &quot;recurrence&quot; : { <br /> &quot;yearly&quot;: {<br /> &quot;type2: {<br /> &quot;rank&quot;: 1,<br /> &quot;dayOfTheWeek&quot;: 2<br /> &quot;month&quot;: 1<br /> }<br /> &quot;occursAt&quot; : {<br /> &quot;hour&quot;: 12,<br /> &quot;minute&quot;: 2<br /> }<br /> }<br /> }<br />},<br /> &quot;timezoneOffset&quot;: &quot;-7:00&quot;<br /> },</p><br /><p><b>&quot;Run now job schedule&quot;</b><br />&quot;schedule&quot;: {<br /> &quot;runNow&quot;: true<br /> }</p>

    Endpoint: GET /statsCollector/job/scheduled

    Parameters:
        currentlyRunningJob (boolean, optional): If set to true, return all currently running job details
        jobCategory (integer, optional): Filter currently running jobs by job category. Identifies the type of job. <br />1 = TestJob,<br /> 2 = Orchestrator Report, <br />3 = Orchestrator Backup, <br />4 = Appliance Reboot/Shutdown, <br />5 = Appliance QOS Scheduling, <br />6 = IPsec Pre-shared Key Rotation, <br />7 = ikeless Seed Rotation, <br />8 = Auto MTU Discover,<br />10 = Azure Get Data
        jobType (integer, optional): Filter currently running jobs by job type.<br />1 = User defined job and <br />2 = System job

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_JOB_SCHEDULED
    query_params = []
    if currentlyRunningJob is not None:
        query_params.append(f"currentlyRunningJob={currentlyRunningJob}")
    if jobCategory is not None:
        query_params.append(f"jobCategory={jobCategory}")
    if jobType is not None:
        query_params.append(f"jobType={jobType}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_stats_collector(jobId):
    """
    Delete stats collector jobs by job category and job id.

    Endpoint: DELETE /statsCollector/job

    Parameters:
        jobId (integer, required): The id of the job.

    Returns:
        Response data and status code
    """
    url = GmsRestURL.STATSCOLLECTOR_JOB
    query_params = []
    if jobId is not None:
        query_params.append(f"jobId={jobId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = deleteGmsRestSession(url)
    
    # Validate response
    return response
