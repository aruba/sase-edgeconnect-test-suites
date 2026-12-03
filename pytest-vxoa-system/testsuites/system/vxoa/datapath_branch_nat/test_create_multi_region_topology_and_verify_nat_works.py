import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_multi_region_topology_and_verify_nat_works
]
class TestCreateMultiRegionTopology(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53399:Create a multi region topology and verify NAT works
    author: Roxanne
    """

    def init_sps(self):
        self.sps_name = ['AutoSFW4-ECVB', 'AutoSFW4-ECVA', 'AutoSFW4-ECVC']
        self.tgs = createSpecificTgInfos(['tgb1', 'tga1', 'tgc1'], 'full')
        self.tgb = self.tgs[0]
        self.tga = self.tgs[1]
        self.tgc = self.tgs[2]

    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""
        self.regions = ['RegionA', 'RegionB']

    def configNATPool(self, sp):
        pass

    def test_create_multi_region_topology_and_verify_nat_works(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        self.addLabels()
        self.addRegions()
        self.assignRegions()
        self.configureHubs()
        self.applyOverlay()

    def after(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.removeRegions()
        self.removeHubs()

    def addRegions(self):
        self.step.genStep("Add regions %s." % self.regions)
        for region in self.regions:
            postGmsRestSession(GmsRestURL.REGIONS_NAME, {"regionName":region})

    def unassignRegions(self):
        sp_region = {}
        self.step.genStep("Unassign regions to appliances.")
        sp_region[self.a_ne] = 0
        sp_region[self.c_ne] = 0
        sp_region[self.b_ne] = 0
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def assignRegions(self):
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('B')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('C')][0]['id']

        sp_region = {}
        region_id = []
        regions_rest = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in regions_rest:
                if region == data['regionName']:
                    region_id.append(data['regionId'])

        sp_region = [{"nePk": self.a_ne, "regionId": region_id[0]},
                     {"nePk": self.c_ne, "regionId": region_id[0]},
                     {"nePk": self.b_ne, "regionId": region_id[1]}]
        self.step.genStep("Assign region B to appliance B, Assign region A to Appliance A and C")
        postGmsRestSession(GmsRestURL.REGIONS_APP, sp_region)

    def removeRegions(self):
        self.step.genStep("Remove regions: %s." % self.regions)
        rest_data = getGmsRestSession(GmsRestURL.REGIONS_NAME)
        for region in self.regions:
            for data in rest_data:
                if region == data['regionName']:
                    self.step.genStep("Remove region: %s." % region)
                    deleteGmsRestSession(GmsRestURL.REGION_DELETE % str(data['regionId']))

    def applyOverlay(self):
        self.step.genStep("Add overlay and apply it to the appliance.")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.ol_name = "test"
        self.tunnel_names = ["to_%s_test" % self.sps_name[1]]
        ol = {"name": self.ol_name}
        self.ol_id = self.gmsrest.addOverlay(ol)
        def_data = {"1": {
                "0": {"name": self.ol_name, "id": 1,
                     "topology": {"topologyType": 2, "hubs": [], "useRegions": True, "externalHubs": []}, "match": {
                       "overlayAcl": "{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                     "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                     "useBackupOnBrownout": False, "trafficClass": "1",
                     "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                           "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                     "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}}, "zoneId": 0},
               "1": {"name": self.ol_name, "id": 1,
                     "topology": {"topologyType": 2, "hubs": [], "useRegions": True, "externalHubs": []}, "match": {
                       "overlayAcl": "{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                     "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                     "useBackupOnBrownout": False, "trafficClass": "1",
                     "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                           "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                     "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}}, "zoneId": 0},
               "2": {"name": self.ol_name, "id": 1,
                     "topology": {"topologyType": 2, "hubs": [], "useRegions": True, "externalHubs": []}, "match": {
                       "overlayAcl": "{\"data\":{\"Overlay_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
                     "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                     "wanPorts": {"primary": ["1"], "backup": [], "multiCrossConnect": {}}, "bondingPolicy": 2,
                     "useBackupOnBrownout": False, "trafficClass": "1",
                     "tunnelUsagePolicy": {"1": {"condition": 1, "links": ["1-1"]},
                                           "2": {"condition": 2, "links": ["1-1"]}}, "boostTraffic": False,
                     "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                     "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}}, "zoneId": 0}
        }}
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, def_data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        time.sleep(30)

        # b: to a 1+1;  c: to a, 1+1;  a: to b, to c
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

    def configureHubs(self):
        self.step.genStep("Configure hub for appliance.")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne, {'id': self.a_ne, 'networkRole': 1})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, {'id': self.b_ne, 'networkRole': 1})

    def removeHubs(self):
        self.step.genStep("Remove hub for appliance.")
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.a_ne, {'id': self.a_ne, 'networkRole': 0})
        postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % self.b_ne, {'id': self.b_ne, 'networkRole': 0})

    def addLabels(self):
        self.step.genStep("Add labels to interfaces.")
        for i,sp in enumerate(self.sps):
            cmds = [x for x in sp['init_script'].splitlines() if 'label' in x]
            list(map(lambda x: self.spsessions[i].execute(x), cmds))
            self.spsessions[i].execute("write memory")