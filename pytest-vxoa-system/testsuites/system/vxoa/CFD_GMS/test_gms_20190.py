import lab_credentials
import pytest
import logging
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re


pytestmark = [
    pytest.mark.systemtest_gms_cfd,
    pytest.mark.test_gms_20190
]
class TestTE766GMS20190(SystemVxoaTemp, TestCase):
    """
    VXOA-61433: TE-766 CFD Automation GMS-20190 Cat - default overlay tunnels from new AWS hubs not configured
    author: rbaranwal
    """

    def setUp(self):
        self.base_init()
        self.spsessions = self.allspsessions
        self.appliances = self.drive_data['appliances']
        self.HA_appliances = self.drive_data['HA_appliances']
        self.HA_interfaces = self.drive_data['HA_interfaces']
        self.new_labels = self.drive_data['labels']
        self.region = self.drive_data['region'][0]
        self.hubs = self.drive_data['hubs']
        self.ol_tunnels = self.drive_data['ol_tunnels']
        self.ul_tunnels = self.drive_data['underlay_tunnels']
        self.nepks = [self.gmsrest.getAppliancesNepk(sp['name']) for sp in self.sps]

    def test_gms_20190(self):
        self.step.genStep("Configuring new labels")
        self.create_label(name=self.new_labels[0])
        self.create_label(name=self.new_labels[1], topology=2)
        self.label_ids = self.get_label_id(self.new_labels)
        time.sleep(90)
        self.step.genStep("Configuring labels on wan interfaces")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.new_labels[0]])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.new_labels[1]])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.new_labels[1]])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.new_labels[1]])
        self.step.genStep("Configuring HA group for appliances %s %s" % (self.HA_appliances[0], self.HA_appliances[1]))
        self.createHAgroup(appliance1=self.HA_appliances[0], appliance2=self.HA_appliances[1],
                           haint1=self.HA_interfaces[0],
                           haint2=self.HA_interfaces[1], hasubnet=(lab_credentials.get('ip_2853') + "/24"), mask=30, vlanstart=100, app1_lan_ha_ips=[], app1_wan_ha_ips=[], app1_wan_ha_nexthops=[], app2_lan_ha_ips=[], app2_wan_ha_ips=[], app2_wan_ha_nexthops=[])
        self.step.genStep("Configuring regions and apply it to appliances")
        self.applyRegion(region=self.region, nepks=self.nepks)
        self.step.genStep("Configuring hubs")
        self.configureasHub([self.gmsrest.getAppliancesNepk(name) for name in self.hubs])
        for name in self.hubs:
            nepk = self.gmsrest.getAppliancesNepk(name)
        self.enableSubnetSharingSps(self.sps)
        self.applyRegionalOverlay()

    def applyRegion(self, region=None, nepks=None):
        postGmsRestSession(GmsRestURL.REGIONS, {"regionName": self.region})
        sp_region = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for data in regions_rest:
            if data['regionName'] == self.region:
                region_id = data['regionId']
                break
        for nepk in nepks:
            sp_region.append({"nePk": nepk, "regionId": region_id})
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def removeRegion(self):
        sp_region={}
        for nepk in self.nepks:
            sp_region[nepk] = 0
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for data in regions_rest:
            if data['regionName'] == self.region:
                region_id = data['regionId']
                break
        deleteGmsRestSession(GmsRestURL.REGION_DELETE % region_id)

    def configureasHub(self, nepks):
        for nepk in nepks:
            postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % nepk, {"id":nepk,"networkRole":1})

    def enableSubnetSharingSps(self, sps=None, add_local_lan=True, add_local_wan=True, add_local_metric=0, rtmap_to_subshare="default_rtmap_to_subsh",
                                     add_local_communities=False, local_communities="", local_asn_filter=False):
        self.step.genStep("Enabling Subnet sharing for all SPs")
        if sps is None:
            sps = self.sps
        self.beyond90 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0386')))
        if self.beyond90:
            subnet_data = {"auto_subnet": {"self": True, "vrf": { "0" : {"add_local_lan": True, "add_local_wan": True, "add_local_metric": add_local_metric,
                                                                         "rtmap_to_subshare": "default_rtmap_to_subsh", "add_local_communities": add_local_communities,
                                                                         "local_communities": local_communities, "local_asn_filter": local_asn_filter}}}}
        else:
            subnet_data = {"auto_subnet": {"add_local_lan": True, "add_local_wan": True,
                                           "add_local_metric": add_local_metric,
                                           "rtmap_to_subshare": "default_rtmap_to_subsh",
                                           "add_local_communities": add_local_communities,
                                           "local_communities": local_communities,
                                           "local_asn_filter": local_asn_filter}}
        list(map(lambda x: appliancePostBySp(RestURL.SYSTEM, subnet_data, x), sps))
        self.step.genInfo("Subnet sharing enabled for all SPs")

    def applyRegionalOverlay(self):
        self.createBIO()
        self.ol = {"1":{
            "0":{"name":"Catchall","id":1,"topology":{"topologyType":1,"hubs":[],"useRegions":True,"externalHubs":[]},
                 "match":{"overlayAcl":"{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                 "brownoutThresholds":{"loss":0,"latency":0,"jitter":0},
                 "wanPorts":{"primary":[self.label_ids[0],self.label_ids[1]],"secondary":[],"backup":[],"multiCrossConnect":{"Group1":[self.label_ids[0],self.label_ids[1]]}},
                 "bondingPolicy":2,"useBackupOnBrownout":False,"pathLoading":3,"minFecPercentage":2,"maxFecPercentage":20,
                 "disqualifyBehavior":1,"linkReorderFrequency":2,"minPOCWait":0,"maxPOCWait":100,"fecWaitTime":80,
                 "useSecondaryOnBrownout":False,
                 "trafficClass":"1",
                 "boostTraffic":False,"overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be",
                 "internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":None}, "zoneId":0},
            "1":{"name":"Catchall","id":1,"topology":{"topologyType":1,"hubs":[],"useRegions":True,"externalHubs":[]},
                 "match":{"overlayAcl":"{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                 "brownoutThresholds":{"loss":0,"latency":0,"jitter":0},
                 "wanPorts":{"primary":[self.label_ids[0],self.label_ids[1]],"secondary":[],"backup":[],"multiCrossConnect":{"Group1":[self.label_ids[0],self.label_ids[1]]}},
                 "bondingPolicy":2,"useBackupOnBrownout":False,"pathLoading":3,"minFecPercentage":2,"maxFecPercentage":20,
                 "disqualifyBehavior":1,"linkReorderFrequency":2,"minPOCWait":0,"maxPOCWait":100,"fecWaitTime":80,
                 "useSecondaryOnBrownout":False,
                 "trafficClass":"1","boostTraffic":False,
                 "overlayFallbackOption":"3","lanDscp":"trust-lan","wanDscp":"be",
                 "internetPolicy":{"policyList":["backhaul_via_overlay"],"localBreakout":None}, "zoneId":0}}}
        self.step.genStep("Add overlay and apply it to the appliance.")
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.ol)
        self.gmsrest.addApplyOverlays(nepk=self.nepks)
        time.sleep(60)
        self.step.genStep("Verify overlay tunnels are up")
        for tunnel in self.ol_tunnels:
            assert_true(self.verifyTunnelUp(tunnel), "Tunnel %s did not come up" % tunnel)
        self.step.genStep("Verify underlay tunnels are up")
        for tunnel in self.ul_tunnels:
            assert_true(self.verifyTunnelUp(tunnel), "Tunnel %s did not come up" % tunnel)

    def tearDown(self):
        self.removeRegion()
        self.deleteHAgroup()
        self.removeBIO()
        self.step.genStep("Configuring labels on wan interfaces")
        self.update_deployment_profile(sp=self.sps[0], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[0]])
        self.update_deployment_profile(sp=self.sps[1], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[0]])
        self.update_deployment_profile(sp=self.sps[2], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[0]])
        self.update_deployment_profile(sp=self.sps[3], all_update=False, label_update=True, interfaces=["wan0"],
                                       labels=[self.dep_labels[0]])
