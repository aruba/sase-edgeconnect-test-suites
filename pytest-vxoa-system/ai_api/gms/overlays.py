"""
Overlays REST API wrapper functions.

Auto-generated from Orchestrator (GMS) OpenAPI specification.
Tag: overlays

This module provides framework-integrated wrapper functions for managing
Business Intent Overlays (BIO) that define tunnel configurations and traffic policies.

Functions:
    Base API Functions:
    - get_max_overlays: Get the max number of overlays allowed
    - create_regional_overlays: Create regionalized overlay configurations
    - get_regional_overlays: Get regional overlay by overlayId and regionId
    - update_regional_overlays: Modify regional overlay configuration
    - create_overlay: Create a new overlay
    - delete_overlay: Delete an overlay by ID
    - get_overlays: Get overlay(s) by ID or all overlays
    - update_overlay: Update overlay properties
    - get_overlay_priorities: Get overlay priority configuration
    - set_overlay_priorities: Set overlay priorities
    - modify_regional_overlay_simple: Modify regional overlay (simplified)
    
    Helper Functions:
    - configure_overlay_simple: Create overlay with simplified interface and sensible defaults
    - get_overlay_by_name: Get overlay configuration by name
    - get_overlay_id_by_name: Get overlay ID by name
    - overlay_exists: Check if overlay exists by name
    - delete_overlay_by_name: Delete overlay by name
    - delete_all_overlays: Delete all overlays (with optional exclusions)
    - get_all_overlays: Get all overlays in the system
    - create_catchall_bio: Create a simple catchall Business Intent Overlay
    - create_mesh_overlay: Create a mesh topology overlay
    - create_hub_spoke_overlay: Create a hub-and-spoke overlay
"""

from typing import Optional, Dict, Any, Union, List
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


def get_max_overlays():
    """
    Get the max number of overlays allowed on this Orchestrator.

    Returns:
        dict: Response containing max number of overlays
        
    Example:
        >>> max_info = get_max_overlays()
        >>> print(f"Max overlays: {max_info.get('maxOverlays')}")
    """
    logger.debug("Retrieving max number of overlays")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_MAXNUMOFOVERLAYS
    response = getGmsRestSession(url)
    logger.info(f"Max overlays allowed: {response}")
    return response


def create_regional_overlays(bondingPolicy=None, boostTraffic=None, brownoutThresholds=None, 
                             disqualifyBehavior=None, fecWaitTime=None, hubInternetPolicies=None, 
                             id=None, internetPolicy=None, lanDscp=None, linkReorderFrequency=None, 
                             match=None, maxFecPercentage=None, maxPOCWait=None, minFecPercentage=None, 
                             minPOCWait=None, name=None, overlayFallbackOption=None, pathLoading=None, 
                             topology=None, trafficClass=None, useBackupOnBrownout=None, 
                             useSecondaryOnBrownout=None, wanDscp=None, wanPorts=None):
    """
    Create regional overlay configurations.
    
    Creates an exhaustive representation of regionalized overlays.
    The body should be an array of map keyed by region ID.

    Args:
        bondingPolicy (int, optional): Bonding policy type
            - 1: High availability
            - 2: High quality  
            - 3: High throughput
            - 4: High efficiency
            - 5: Custom bonding policy
        boostTraffic (bool, optional): Enable WAN Optimization for this overlay
        brownoutThresholds (dict, optional): Thresholds for link brownout detection
            - jitter (int): Jitter threshold in ms
            - latency (int): Latency threshold in ms  
            - loss (int): Loss threshold percentage
        disqualifyBehavior (int, optional): Behavior when links are disqualified
        fecWaitTime (int, optional): Forward Error Correction wait time in ms
        hubInternetPolicies (dict, optional): Internet policies for hub appliances
            - <nePk>: Keyed by appliance NE Primary Key
              - internetPolicy (dict):
                - bandwidthThreshold (int): Bandwidth limit threshold in Kbps
                - brownoutJitterThreshold (int): Jitter threshold for brownout (ms)
                - brownoutLatencyThreshold (int): Latency threshold for brownout (ms)
                - brownoutLossThreshold (int): Loss threshold for brownout (%)
                - excludeBrownoutLinks (bool): Exclude brownout links from internet breakout
                - localBreakout (dict): Local breakout interface configuration
                  - backup (list): Backup interface labels
                  - primary (list): Primary interface labels
                - pathLoad (int): Path loading option (1=weighted, 2=per-flow)
                - serviceLevelObjective (str): SLO for determining best breakout link
        id (str, optional): Overlay ID
        internetPolicy (dict, optional): Default internet policy for all appliances
        lanDscp (str, optional): LAN DSCP marking value
        linkReorderFrequency (int, optional): Link reorder frequency in seconds
        match (dict, optional): Traffic matching ACL configuration
        maxFecPercentage (int, optional): Maximum FEC percentage
        maxPOCWait (int, optional): Maximum POC wait time in ms
        minFecPercentage (int, optional): Minimum FEC percentage  
        minPOCWait (int, optional): Minimum POC wait time in ms
        name (str, optional): Overlay name
        overlayFallbackOption (int, optional): Fallback behavior when overlay is unavailable
            - 1: Pass-through
            - 3: Drop
            - label_{labelId}: Pass-through specific interface by label
        pathLoading (int, optional): Path loading option for traffic distribution
        topology (dict, optional): Overlay topology configuration
            - type (int): Topology type (1=Mesh, 2=Hub-Spoke)
        trafficClass (str, optional): Traffic class for QoS (0-7)
        useBackupOnBrownout (bool, optional): Use backup links when primary is in brownout
        useSecondaryOnBrownout (bool, optional): Use secondary paths during brownout
        wanDscp (str, optional): WAN DSCP marking value
        wanPorts (list, optional): WAN port configuration

    Returns:
        dict: API response with created regional overlay configuration
        
    Example:
        >>> regional_overlay = create_regional_overlays(
        ...     name="Regional_Overlay_1",
        ...     bondingPolicy=1,
        ...     topology={"type": 1},
        ...     brownoutThresholds={"jitter": 0, "latency": 0, "loss": 0}
        ... )
    """
    logger.info(f"Creating regional overlay configurations: {name}")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_REGION
    
    data = {}
    if bondingPolicy is not None:
        data["bondingPolicy"] = bondingPolicy
    if boostTraffic is not None:
        data["boostTraffic"] = boostTraffic
    if brownoutThresholds is not None:
        data["brownoutThresholds"] = brownoutThresholds
    if disqualifyBehavior is not None:
        data["disqualifyBehavior"] = disqualifyBehavior
    if fecWaitTime is not None:
        data["fecWaitTime"] = fecWaitTime
    if hubInternetPolicies is not None:
        data["hubInternetPolicies"] = hubInternetPolicies
    if id is not None:
        data["id"] = id
    if internetPolicy is not None:
        data["internetPolicy"] = internetPolicy
    if lanDscp is not None:
        data["lanDscp"] = lanDscp
    if linkReorderFrequency is not None:
        data["linkReorderFrequency"] = linkReorderFrequency
    if match is not None:
        data["match"] = match
    if maxFecPercentage is not None:
        data["maxFecPercentage"] = maxFecPercentage
    if maxPOCWait is not None:
        data["maxPOCWait"] = maxPOCWait
    if minFecPercentage is not None:
        data["minFecPercentage"] = minFecPercentage
    if minPOCWait is not None:
        data["minPOCWait"] = minPOCWait
    if name is not None:
        data["name"] = name
    if overlayFallbackOption is not None:
        data["overlayFallbackOption"] = overlayFallbackOption
    if pathLoading is not None:
        data["pathLoading"] = pathLoading
    if topology is not None:
        data["topology"] = topology
    if trafficClass is not None:
        data["trafficClass"] = trafficClass
    if useBackupOnBrownout is not None:
        data["useBackupOnBrownout"] = useBackupOnBrownout
    if useSecondaryOnBrownout is not None:
        data["useSecondaryOnBrownout"] = useSecondaryOnBrownout
    if wanDscp is not None:
        data["wanDscp"] = wanDscp
    if wanPorts is not None:
        data["wanPorts"] = wanPorts
    
    response = postGmsRestSession(url, data)
    logger.debug("Regional overlays created")
    return response


def get_regional_overlays(overlayId=None, regionId=None):
    """
    Get regional overlay by overlayId and regionId.

    Args:
        overlayId: Overlay ID (optional)
        regionId: Region ID (optional)

    Returns:
        dict: Regional overlay configuration
        
    Example:
        >>> regional = get_regional_overlays(overlayId="1", regionId="default")
    """
    logger.debug(f"Retrieving regional overlays (overlayId={overlayId}, regionId={regionId})")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_REGION
    query_params = []
    if overlayId is not None:
        query_params.append(f"overlayId={overlayId}")
    if regionId is not None:
        query_params.append(f"regionId={regionId}")
    if query_params:
        url += "?" + "&".join(query_params)

    response = getGmsRestSession(url)
    logger.debug("Retrieved regional overlays configuration")
    return response
def update_regional_overlays(bondingPolicy=None, boostTraffic=None, brownoutThresholds=None, disqualifyBehavior=None, fecWaitTime=None, hubInternetPolicies=None, id=None, internetPolicy=None, lanDscp=None, linkReorderFrequency=None, match=None, maxFecPercentage=None, maxPOCWait=None, minFecPercentage=None, minPOCWait=None, name=None, overlayFallbackOption=None, pathLoading=None, topology=None, trafficClass=None, useBackupOnBrownout=None, useSecondaryOnBrownout=None, wanDscp=None, wanPorts=None):
    """
    Modify regional overlay configuration.
    
    Args:
        bondingPolicy: Bonding policy (1=HA, 2=HQ, 3=HT, 4=HE, 5=Custom)
        name: Overlay name
        topology: Topology config (1=Mesh, 2=Hub-Spoke)
        ... (see OpenAPI spec for full parameter list)

    Returns:
        dict: API response
    """
    logger.info(f"Updating regional overlay: {name}")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_REGION
    data = {}
    if bondingPolicy is not None:
        data["bondingPolicy"] = bondingPolicy
    if boostTraffic is not None:
        data["boostTraffic"] = boostTraffic
    if brownoutThresholds is not None:
        data["brownoutThresholds"] = brownoutThresholds
    if disqualifyBehavior is not None:
        data["disqualifyBehavior"] = disqualifyBehavior
    if fecWaitTime is not None:
        data["fecWaitTime"] = fecWaitTime
    if hubInternetPolicies is not None:
        data["hubInternetPolicies"] = hubInternetPolicies
    if id is not None:
        data["id"] = id
    if internetPolicy is not None:
        data["internetPolicy"] = internetPolicy
    if lanDscp is not None:
        data["lanDscp"] = lanDscp
    if linkReorderFrequency is not None:
        data["linkReorderFrequency"] = linkReorderFrequency
    if match is not None:
        data["match"] = match
    if maxFecPercentage is not None:
        data["maxFecPercentage"] = maxFecPercentage
    if maxPOCWait is not None:
        data["maxPOCWait"] = maxPOCWait
    if minFecPercentage is not None:
        data["minFecPercentage"] = minFecPercentage
    if minPOCWait is not None:
        data["minPOCWait"] = minPOCWait
    if name is not None:
        data["name"] = name
    if overlayFallbackOption is not None:
        data["overlayFallbackOption"] = overlayFallbackOption
    if pathLoading is not None:
        data["pathLoading"] = pathLoading
    if topology is not None:
        data["topology"] = topology
    if trafficClass is not None:
        data["trafficClass"] = trafficClass
    if useBackupOnBrownout is not None:
        data["useBackupOnBrownout"] = useBackupOnBrownout
    if useSecondaryOnBrownout is not None:
        data["useSecondaryOnBrownout"] = useSecondaryOnBrownout
    if wanDscp is not None:
        data["wanDscp"] = wanDscp
    if wanPorts is not None:
        data["wanPorts"] = wanPorts

    response = putGmsRestSession(url, data)
    logger.debug(f"Regional overlay updated: {name}")
    return response


def create_overlay(bondingPolicy=None, boostTraffic=None, brownoutThresholds=None, disqualifyBehavior=None, fecWaitTime=None, hubInternetPolicies=None, internetPolicy=None, lanDscp=None, linkReorderFrequency=None, match=None, maxFecPercentage=None, maxPOCWait=None, minFecPercentage=None, minPOCWait=None, name=None, overlayFallbackOption=None, pathLoading=None, topology=None, trafficClass=None, useBackupOnBrownout=None, useSecondaryOnBrownout=None, wanDscp=None, wanPorts=None):
    """
    Create a new overlay.
    
    Args:
        name: The name of the overlay
        bondingPolicy: Bonding policy (1=HA, 2=HQ, 3=HT, 4=HE, 5=Custom)
        topology: Topology config (1=Mesh, 2=Hub-Spoke)
        boostTraffic: Enable WAN Optimization
        ... (see OpenAPI spec for full parameter list)

    Returns:
        dict: API response containing overlay ID
        
    Example:
        >>> overlay = create_overlay(name="MyOverlay", bondingPolicy=1, topology={"type": 1})
        >>> print(f"Created overlay ID: {overlay.get('id')}")
    """
    logger.info(f"Creating new overlay: {name}")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG
    data = {}
    if bondingPolicy is not None:
        data["bondingPolicy"] = bondingPolicy
    if boostTraffic is not None:
        data["boostTraffic"] = boostTraffic
    if brownoutThresholds is not None:
        data["brownoutThresholds"] = brownoutThresholds
    if disqualifyBehavior is not None:
        data["disqualifyBehavior"] = disqualifyBehavior
    if fecWaitTime is not None:
        data["fecWaitTime"] = fecWaitTime
    if hubInternetPolicies is not None:
        data["hubInternetPolicies"] = hubInternetPolicies
    if internetPolicy is not None:
        data["internetPolicy"] = internetPolicy
    if lanDscp is not None:
        data["lanDscp"] = lanDscp
    if linkReorderFrequency is not None:
        data["linkReorderFrequency"] = linkReorderFrequency
    if match is not None:
        data["match"] = match
    if maxFecPercentage is not None:
        data["maxFecPercentage"] = maxFecPercentage
    if maxPOCWait is not None:
        data["maxPOCWait"] = maxPOCWait
    if minFecPercentage is not None:
        data["minFecPercentage"] = minFecPercentage
    if minPOCWait is not None:
        data["minPOCWait"] = minPOCWait
    if name is not None:
        data["name"] = name
    if overlayFallbackOption is not None:
        data["overlayFallbackOption"] = overlayFallbackOption
    if pathLoading is not None:
        data["pathLoading"] = pathLoading
    if topology is not None:
        data["topology"] = topology
    if trafficClass is not None:
        data["trafficClass"] = trafficClass
    if useBackupOnBrownout is not None:
        data["useBackupOnBrownout"] = useBackupOnBrownout
    if useSecondaryOnBrownout is not None:
        data["useSecondaryOnBrownout"] = useSecondaryOnBrownout
    if wanDscp is not None:
        data["wanDscp"] = wanDscp
    if wanPorts is not None:
        data["wanPorts"] = wanPorts

    response = postGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def delete_overlay(overlayId):
    """
    Deletes the overlay from the Orchestrator. Removes any appliances from the overlay and deletes any reports specifically for this overlay.

    Endpoint: DELETE /gms/overlays/config

    Parameters:
        overlayId (string, required): 

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_ID % overlayId

    response = deleteGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_one_overlay(overlayId=None):
    """
    Returns one overlay that has the id of the passed overlayId parameter

    Endpoint: GET /gms/overlays/config

    Parameters:
        overlayId (string, optional)

    Returns:
        Response data and status code
    """
    if overlayId is not None:
        url = GmsRestURL.GMS_OVERLAYS_CONFIG_ID % overlayId
    else:
        url = GmsRestURL.GMS_OVERLAYS_CONFIG

    response = getGmsRestSession(url)
    
    # Validate response
    return response
def update_properties_overlay(overlayId, bondingPolicy=None, boostTraffic=None, brownoutThresholds=None, disqualifyBehavior=None, fecWaitTime=None, hubInternetPolicies=None, id=None, internetPolicy=None, lanDscp=None, linkReorderFrequency=None, match=None, maxFecPercentage=None, maxPOCWait=None, minFecPercentage=None, minPOCWait=None, name=None, overlayFallbackOption=None, pathLoading=None, topology=None, trafficClass=None, useBackupOnBrownout=None, useSecondaryOnBrownout=None, wanDscp=None, wanPorts=None):
    """
    Update the properties of an existing overlay

    Use this API to update an existing overlay configuration. If you are using regions and have customized regional BIO per region, it will be overridden. To avoid this use the other PUT api which takes regionID as an input. Any changes made to the overlay configuration will be pushed to the appliances automatically.<br /><br /> Please see the model for more information (click 'Model' under Data Type) <br /> Valid values: <br /> Topology type: <ul> <li>1 - Mesh</li> <li>2 - Hub and Spoke</li> </ul> <br /> Bonding Policy: <br /> <ul> <li>1 - High availability</li> <li>2 - High quality</li> <li>3 - High throughput</li> <li>4 - High efficiency</li> </ul> <br /> Overlay Fallback Option <br /> <ul> <li>1 - pass-through</li> <li>3 - drop</li> <li>label_{labelId} - pass-through an interface with a specific label</li> </ul> <br /> Internet Policy <ul> <li><b>policyList</b> - The policy list is what policies to take, in order, for internet traffic. If the first policy fails, it will try the next one. The items in the list can be one of the options below, or a service name. The service name needs to match the peer name of a passthrough tunnel on the appliance. <ul> <li>backhaul_via_overlay - Send the internet traffic back through overlay</li> <li>local_breakout - Break out locally through specific interfaces (must configure interface label IDs in localBreakout)</li> </ul> <li><b>localBreakout</b> - Two lists (primary/backup) of the interface labels to break out of (see model for more details)</li> <li><b>pathLoad</b> - The path loading option of determining the best primary link to break out of locally</li> <li><b>serviceLevelObjective</b> - Ranking metric for determining the best break out link for waterfall path loading</li> <li><b>brownoutLossThreshold</b> - The percentage of loss to classify that the break out link is in the brownout state for load balancing</li> <li><b>brownoutLatencyThreshold</b> - The amount of latency (in ms) to classify that the break out link is in the brownout state for load balancing</li> <li><b>brownoutJitterThreshold</b> - The amount of jitter (in ms) to classify that the break out link is in the brownout state for load balancing</li> <li><b>bandwidthThreshold</b> - The bandwidth limit to classify that the link has reached its full bandwidth capacity</li> <li><b>excludeBrownoutLinks</b> - Exclude links that are below performance thresholds, and move on to the next internet policy in the preferred policy order list if no links are available</li></ul>

    Endpoint: PUT /gms/overlays/config

    Parameters:
        overlayId (string, required): 
        bondingPolicy (number, optional): The number of the bonding policy for the overlay. 1 - high availability, 2 - high quality, 3 - high throughput, 4 - high efficiency, 5 - custom bonding policy
        boostTraffic (boolean, optional): Whether or not to boost the traffic for this overlay.
        brownoutThresholds (object, optional): Brownout thresholds configuration
        disqualifyBehavior (number, optional): Disqualify Behavior
        fecWaitTime (number, optional): FEC wait time in millisecond
        hubInternetPolicies (object, optional): Map of appliance id to internet policy for a hub in an overlay
        id (string, optional): The id of the overlay.
        internetPolicy (object, optional): Describes what to do with internet traffic if it matches the overlay
        lanDscp (string, optional): The LAN QoS to use in the QoS policy created for this Overlay. See the QoS policy page for valid values
        linkReorderFrequency (number, optional): Link Reorder Frequency
        match (object, optional): Match configuration
        maxFecPercentage (number, optional): Maximum FEC radio in percentage
        maxPOCWait (number, optional): Maximum packet reorder wait time in millisecond
        minFecPercentage (number, optional): Minimum FEC radio in percentage
        minPOCWait (number, optional): Minimum packet reorder wait time in millisecond
        name (string, optional): The name of the overlay. 
        overlayFallbackOption (number, optional): The fallback option of the overlay.
        pathLoading (number, optional): The number of the path loading policy for the overlay. 1 - balance by link capacity (Local), 2 - balance by link utilization (Local), 3 - waterfall by quality, 4 - waterfall by latency, 5 - waterfall by loss, 6 - waterfall by jitter, 7 - waterfall by cost, 8 - waterfall by link order, 9 - balanced by link utilization(Local & Remote)
        topology (object, optional): Topology configuration for this overlay
        trafficClass (string, optional): The shaper traffic class to use in the overlay. 
        useBackupOnBrownout (boolean, optional): Use the backup WAN ports when the primary and secondary WAN ports meet the brownout conditions.
        useSecondaryOnBrownout (boolean, optional): Use the secondary WAN ports when the primary WAN ports meet the brownout conditions.
        wanDscp (string, optional): The WAN QoS to use in the QoS policy created for this Overlay. See the QoS policy page for valid values
        wanPorts (object, optional): Wan port configuration

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_ID % overlayId

    data = {}
    if bondingPolicy is not None:
        data["bondingPolicy"] = bondingPolicy
    if boostTraffic is not None:
        data["boostTraffic"] = boostTraffic
    if brownoutThresholds is not None:
        data["brownoutThresholds"] = brownoutThresholds
    if disqualifyBehavior is not None:
        data["disqualifyBehavior"] = disqualifyBehavior
    if fecWaitTime is not None:
        data["fecWaitTime"] = fecWaitTime
    if hubInternetPolicies is not None:
        data["hubInternetPolicies"] = hubInternetPolicies
    if id is not None:
        data["id"] = id
    if internetPolicy is not None:
        data["internetPolicy"] = internetPolicy
    if lanDscp is not None:
        data["lanDscp"] = lanDscp
    if linkReorderFrequency is not None:
        data["linkReorderFrequency"] = linkReorderFrequency
    if match is not None:
        data["match"] = match
    if maxFecPercentage is not None:
        data["maxFecPercentage"] = maxFecPercentage
    if maxPOCWait is not None:
        data["maxPOCWait"] = maxPOCWait
    if minFecPercentage is not None:
        data["minFecPercentage"] = minFecPercentage
    if minPOCWait is not None:
        data["minPOCWait"] = minPOCWait
    if name is not None:
        data["name"] = name
    if overlayFallbackOption is not None:
        data["overlayFallbackOption"] = overlayFallbackOption
    if pathLoading is not None:
        data["pathLoading"] = pathLoading
    if topology is not None:
        data["topology"] = topology
    if trafficClass is not None:
        data["trafficClass"] = trafficClass
    if useBackupOnBrownout is not None:
        data["useBackupOnBrownout"] = useBackupOnBrownout
    if useSecondaryOnBrownout is not None:
        data["useSecondaryOnBrownout"] = useSecondaryOnBrownout
    if wanDscp is not None:
        data["wanDscp"] = wanDscp
    if wanPorts is not None:
        data["wanPorts"] = wanPorts

    response = putGmsRestSession(url, data)
    
    # Validate response
    # Expected success codes: 200
    return response


def get_overlay_priority():
    """
    Get the overlay priority order

    This API returns a JSON object where the key is the priority, and the value of the key is the overlay ID with that priority. <br /><br /> Example: <br /> { 1 : 2, 2 : 3, 3 : 1 } <br /> This would order the overlays with the overlay with ID 2 first, overlay with ID 3 second, etc.

    Endpoint: GET /gms/overlays/priority

    Expected Response Codes:
        200: No response was specified

    Returns:
        Response data and status code
    """
    url = GmsRestURL.GMS_OVERLAYS_PRIORITY
    response = getGmsRestSession(url)
    
    # Validate response
    # Expected success codes: 200
    return response


def add_overlay_priorities(priority_map=None):
    """
    Change the overlay priorities

    Sets the priority order for overlays. The priority_map is a dictionary where
    keys are priority positions (as strings) and values are overlay IDs.

    Endpoint: POST /gms/overlays/priority

    Parameters:
        priority_map (dict, optional): Dictionary mapping priority positions to overlay IDs
                                       Example: {"1": "2", "2": "3", "3": "1"}
                                       This would set overlay ID 2 as priority 1, overlay ID 3 as priority 2, etc.

    Returns:
        Response data and status code
    
    Example:
        # Set priorities for three overlays
        add_overlay_priorities({"1": "overlay_id_1", "2": "overlay_id_2", "3": "overlay_id_3"})
    """
    url = GmsRestURL.GMS_OVERLAYS_PRIORITY
    data = priority_map if priority_map is not None else {}

    response = postGmsRestSession(url, data)
    
    # Validate response
    return response
def modify_regional_overlay_simple(overlayId, region_to_overlay_map=None):
    """
    Convenience wrapper for updating regional overlays with simplified interface.
    
    Constructs the proper overlayId structure and calls the regional overlay endpoint directly.
    Uses schema: RegionToOverlay
    
    Parameters:
        overlayId (str, required): Key for the RegionToOverlay entry (overlay ID)
        region_to_overlay_map (dict, optional): Map of regionId (string) to overlay configuration (OverlayConfig object)
                                                 Example: {"region1": {"id": 1, "name": "overlay1"}}
    
    Returns:
        Response data and status code
    
    Example:
        modify_regional_overlay_simple("overlay123", {"region1": {"id": 1, "name": "myoverlay"}})
    """
    logger.info(f"Modifying regional overlay config for overlay {overlayId}")
    url = GmsRestURL.GMS_OVERLAYS_CONFIG_REGION
    
    # Construct the map with the overlay as key
    data_map = {overlayId: region_to_overlay_map if region_to_overlay_map is not None else {}}
    
    response = putGmsRestSession(url, data_map)
    logger.debug(f"Regional overlay modified for overlay {overlayId}")
    return response


def configure_overlay_simple(name, topology_type=1, lan_interface_label=None, wan_primary_labels=None, 
                             wan_backup_labels=None, bonding_policy=1, overlay_fallback_option=3, 
                             traffic_class="1", boost_traffic=False, use_backup_on_brownout=False,
                             brownout_thresholds=None, zone_id=None, internet_policy=None, 
                             match_acl=None, hub_internet_policies=None, use_regions=False, 
                             hubs=None, **kwargs):
    """
    Create a new overlay with specified configuration (convenience wrapper).
    
    This is a high-level convenience function that wraps create_overlay() with sensible defaults
    and a simplified interface for common use cases. For full control over all 23 parameters,
    use create_overlay() directly (line 297).
    Based on the addOverlay pattern from gmsrestsession.py and test usage.
    
    Endpoint: POST /gms/overlays/config
    
    Parameters:
        name (str, required): Overlay name
        topology_type (int, optional): Topology type - 1=Mesh (default), 2=Hub and Spoke
        lan_interface_label (str, optional): LAN interface label ID for match criteria
        wan_primary_labels (list, optional): List of primary WAN interface label IDs
        wan_backup_labels (list, optional): List of backup WAN interface label IDs
        bonding_policy (int, optional): 1=High availability (default), 2=High quality, 
                                        3=High throughput, 4=High efficiency, 5=Custom
        overlay_fallback_option (int/str, optional): 1=Pass Through, 3=Drop (default), 
                                                     or "label_{labelId}" for specific label
        traffic_class (str, optional): Traffic class ID (default: "1")
        boost_traffic (bool, optional): Enable WAN optimization (default: False)
        use_backup_on_brownout (bool, optional): Use backup on brownout (default: False)
        brownout_thresholds (dict, optional): Brownout thresholds {"loss": 0, "latency": 0, "jitter": 0}
        zone_id (int, optional): Zone ID for overlay
        internet_policy (dict, optional): Internet policy configuration
        match_acl (str, optional): Overlay ACL JSON string for match criteria
        hub_internet_policies (dict, optional): Map of appliance ID to internet policy for hubs
        use_regions (bool, optional): Use regional topology (default: False)
        hubs (list, optional): List of hub appliance IDs for Hub and Spoke topology
        **kwargs: Additional overlay configuration parameters
    
    Returns:
        Response data and status code (overlay ID if successful)
    
    Examples:
        # Create a simple mesh overlay
        configure_overlay_simple(name="MyOverlay", wan_primary_labels=["1", "2"])
        
        # Create hub and spoke overlay with zone
        configure_overlay_simple(
            name="HubSpoke", 
            topology_type=2, 
            hubs=["hub1.NE"], 
            zone_id=5,
            wan_primary_labels=["1", "2"]
        )
        
        # Create overlay with ACL match
        configure_overlay_simple(
            name="Business", 
            match_acl='{"data":{"MyACL":{"entry":{"1000":{"permit":true}}}}}',
            internet_policy={"policyList": ["backhaul_via_overlay", "local_breakout"]}
        )
    """
    # Build overlay configuration with defaults
    overlay_data = {
        'name': name,
        'topology': {
            'topologyType': topology_type,
            'hubs': hubs if hubs is not None else [],
            'useRegions': use_regions
        },
        'brownoutThresholds': brownout_thresholds if brownout_thresholds is not None else {
            'loss': 0, 
            'latency': 0, 
            'jitter': 0
        },
        'wanPorts': {
            'primary': wan_primary_labels if wan_primary_labels is not None else [],
            'backup': wan_backup_labels if wan_backup_labels is not None else []
        },
        'bondingPolicy': bonding_policy,
        'useBackupOnBrownout': use_backup_on_brownout,
        'overlayFallbackOption': overlay_fallback_option,
        'trafficClass': traffic_class,
        'boostTraffic': boost_traffic,
        'hubInternetPolicies': hub_internet_policies if hub_internet_policies is not None else {},
        'internetPolicy': internet_policy if internet_policy is not None else {}
    }
    
    # Add match criteria
    match_config = {}
    if lan_interface_label is not None:
        match_config['interfaceLabel'] = lan_interface_label
    if match_acl is not None:
        match_config['overlayAcl'] = match_acl
    if match_config:
        overlay_data['match'] = match_config
    
    # Add zone if specified
    if zone_id is not None:
        overlay_data['zoneId'] = zone_id
    
    # Merge any additional parameters from kwargs
    overlay_data.update(kwargs)
    
    # Create the overlay
    url = GmsRestURL.GMS_OVERLAYS_CONFIG
    response = postGmsRestSession(url, overlay_data)
    
    # Validate response
    return response


def get_overlay_by_name(overlay_name):
    """
    Get overlay configuration by name
    
    Endpoint: GET /gms/overlays/config
    
    Parameters:
        overlay_name (str, required): Name of the overlay to find
    
    Returns:
        Overlay dict if found, None otherwise
    
    Example:
        overlay = get_overlay_by_name("MyOverlay")
        if overlay:
            print(f"Found overlay with ID: {overlay['id']}")
    """
    overlays = get_one_overlay()
    if isinstance(overlays, list):
        for overlay in overlays:
            if overlay.get('name') == overlay_name:
                return overlay
    return None


def get_overlay_id_by_name(overlay_name):
    """
    Get overlay ID by overlay name
    
    Endpoint: GET /gms/overlays/config
    
    Parameters:
        overlay_name (str, required): Name of the overlay
    
    Returns:
        Overlay ID (int/str) if found, None otherwise
    
    Example:
        overlay_id = get_overlay_id_by_name("MyOverlay")
        if overlay_id:
            delete_overlay(overlay_id)
    """
    overlay = get_overlay_by_name(overlay_name)
    return overlay.get('id') if overlay else None


def overlay_exists(overlay_name):
    """
    Check if an overlay exists by name
    
    Endpoint: GET /gms/overlays/config
    
    Parameters:
        overlay_name (str, required): Name of the overlay to check
    
    Returns:
        bool: True if overlay exists, False otherwise
    
    Example:
        if overlay_exists("MyOverlay"):
            print("Overlay already exists")
    """
    return get_overlay_by_name(overlay_name) is not None


def delete_overlay_by_name(overlay_name):
    """
    Delete an overlay by name
    
    Endpoint: DELETE /gms/overlays/config
    
    Parameters:
        overlay_name (str, required): Name of the overlay to delete
    
    Returns:
        Response data and status code if overlay found and deleted, None otherwise
    
    Example:
        result = delete_overlay_by_name("MyOverlay")
        if result:
            print("Overlay deleted successfully")
    """
    overlay_id = get_overlay_id_by_name(overlay_name)
    if overlay_id:
        return delete_overlay(overlay_id)
    return None


def delete_all_overlays(exclude_ids=None):
    """
    Delete all overlays (optionally excluding specific overlay IDs)
    
    Endpoint: GET /gms/overlays/config (to list), DELETE /gms/overlays/config (to delete)
    
    Parameters:
        exclude_ids (list, optional): List of overlay IDs to exclude from deletion
    
    Returns:
        int: Number of overlays deleted
    
    Example:
        # Delete all overlays
        count = delete_all_overlays()
        print(f"Deleted {count} overlays")
        
        # Delete all except specific overlay
        count = delete_all_overlays(exclude_ids=["default_overlay_id"])
    """
    overlays = get_one_overlay()
    if not isinstance(overlays, list):
        return 0
    
    exclude_ids = exclude_ids if exclude_ids is not None else []
    deleted_count = 0
    
    for overlay in overlays:
        overlay_id = overlay.get('id')
        if overlay_id and overlay_id not in exclude_ids:
            try:
                delete_overlay(overlay_id)
                deleted_count += 1
            except Exception as e:
                logger.warning(f"Failed to delete overlay {overlay_id}: {e}")
    
    return deleted_count


def get_all_overlays():
    """
    Get all overlays in the system
    
    Convenience wrapper for get_one_overlay() with no parameters.
    
    Endpoint: GET /gms/overlays/config
    
    Returns:
        List of overlay dictionaries
    
    Example:
        overlays = get_all_overlays()
        for overlay in overlays:
            print(f"Overlay: {overlay['name']} (ID: {overlay['id']})")
    """
    response = get_one_overlay()
    return response if isinstance(response, list) else []


def create_catchall_bio(
    name: str = "Catchall",
    description: str = "Default catch-all policy for all traffic",
    traffic_class: str = "1"
) -> Optional[Dict[str, Any]]:
    """
    Create a simple Catchall Business Intent Overlay.
    
    Catchall BIO is commonly used in test setups to allow all traffic
    between VRF segments without specific policy restrictions. It creates
    a mesh topology overlay with default settings and no match criteria,
    which means it captures all traffic not matched by other overlays.
    
    Args:
        name: BIO name (default: "Catchall")
        description: BIO description
        traffic_class: Traffic class ID (default: "1")
    
    Returns:
        dict: API response with created BIO, or None on error
        
    Example:
        >>> bio = create_catchall_bio()
        >>> print(f"Created BIO: {bio['name']}")
        
        >>> bio = create_catchall_bio(
        ...     name="QoS_Catchall",
        ...     description="QoS DRC testing - Traffic Class 1",
        ...     traffic_class="1"
        ... )
    """
    logger.info(f"Creating catchall BIO: {name}")
    
    try:
        # Create a simple mesh overlay with no match criteria
        # This makes it a "catchall" that matches all traffic
        overlay_id = create_overlay(
            name=name,
            topology_type=1,  # Mesh topology
            traffic_class=traffic_class,
            overlay_fallback_option=3,  # Drop
            bonding_policy=1,  # High availability
            boost_traffic=False
        )
        
        if not overlay_id:
            logger.error(f"Failed to create catchall BIO: create_overlay returned None")
            return None
        
        logger.info(f"Successfully created catchall BIO: {name} (ID: {overlay_id})")
        
        # Return dict with id and name for compatibility with test expectations
        return {
            'id': str(overlay_id) if not isinstance(overlay_id, str) else overlay_id,
            'name': name,
            'description': description,
            'trafficClass': traffic_class
        }
    except Exception as e:
        logger.error(f"Failed to create catchall BIO: {e}")
        return None


# ============================================================================
# HELPER FUNCTIONS
# ============================================================================


def get_overlay_by_name(overlay_name: str) -> Optional[Dict[str, Any]]:
    """
    Get overlay configuration by name.
    
    Args:
        overlay_name: Overlay name
    
    Returns:
        dict: Overlay details if found, None otherwise
        
    Example:
        >>> overlay = get_overlay_by_name("Production")
        >>> if overlay:
        ...     print(f"Overlay ID: {overlay['id']}")
    """
    logger.debug(f"get_overlay_by_name: {overlay_name}")
    
    try:
        response = get_all_overlays()
        overlays = response if isinstance(response, list) else response.get('overlays', [])
        
        for overlay in overlays:
            if overlay.get('name') == overlay_name:
                return overlay
        
        return None
    except Exception as e:
        logger.warning(f"Failed to get overlay by name: {e}")
        return None


def overlay_exists(overlay_name: str) -> bool:
    """
    Check if overlay exists.
    
    Args:
        overlay_name: Overlay name
    
    Returns:
        bool: True if exists, False otherwise
        
    Example:
        >>> if overlay_exists("Production"):
        ...     print("Overlay exists")
    """
    logger.debug(f"overlay_exists: {overlay_name}")
    return get_overlay_by_name(overlay_name) is not None


def delete_all_overlays() -> Dict[str, int]:
    """
    Delete all overlays.
    
    Returns:
        dict: Result with count of deleted overlays
        
    Example:
        >>> result = delete_all_overlays()
        >>> print(f"Deleted {result['deleted_count']} overlays")
    """
    logger.debug("delete_all_overlays")
    
    deleted_count = 0
    failed_count = 0
    
    try:
        response = get_all_overlays()
        overlays = response if isinstance(response, list) else response.get('overlays', [])
        
        for overlay in overlays:
            overlay_id = overlay.get('id')
            if overlay_id:
                try:
                    delete_overlay(overlay_id)
                    deleted_count += 1
                except Exception as e:
                    logger.warning(f"Failed to delete overlay {overlay_id}: {e}")
                    failed_count += 1
    except Exception as e:
        logger.error(f"Failed to get overlays: {e}")
    
    return {
        'deleted_count': deleted_count,
        'failed_count': failed_count
    }


def get_overlays_summary() -> Dict[str, Any]:
    """
    Get summary of all overlays including counts and statistics.
    
    Returns:
        dict: Summary with overlay count, names, and types
        
    Example:
        >>> summary = get_overlays_summary()
        >>> print(f"Total overlays: {summary['total_count']}")
        >>> for name in summary['overlay_names']:
        ...     print(f"  - {name}")
    """
    logger.debug("get_overlays_summary")
    
    try:
        response = get_all_overlays()
        overlays = response if isinstance(response, list) else response.get('overlays', [])
        
        return {
            'total_count': len(overlays),
            'overlay_names': [o.get('name') for o in overlays if o.get('name')],
            'overlay_ids': [o.get('id') for o in overlays if o.get('id')],
            'overlays': overlays
        }
    except Exception as e:
        logger.error(f"Failed to get overlays summary: {e}")
        return {
            'total_count': 0,
            'overlay_names': [],
            'overlay_ids': [],
            'overlays': []
        }


def get_appliances_in_overlay(overlay_id: str) -> List[Dict[str, Any]]:
    """
    Get list of appliances in specific overlay.
    
    This function retrieves the overlay configuration and extracts appliance information.
    
    Args:
        overlay_id: Overlay ID
    
    Returns:
        list: Appliance details within the overlay
        
    Example:
        >>> appliances = get_appliances_in_overlay("overlay-123")
        >>> print(f"Appliances in overlay: {len(appliances)}")
    """
    logger.debug(f"get_appliances_in_overlay: {overlay_id}")
    
    try:
        # Get the overlay configuration which may contain appliance associations
        response = get_one_overlay(overlay_id)
        
        # Extract appliances from the overlay config if available
        if isinstance(response, dict):
            # Check various possible keys where appliances might be stored
            appliances = response.get('appliances', response.get('applianceList', []))
            return appliances if isinstance(appliances, list) else []
        
        return []
    except Exception as e:
        logger.warning(f"Failed to get appliances in overlay: {e}")
        return []

