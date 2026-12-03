import pytest
import time

from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_number_label_associate_vlan
]
class TestVlanNumberLabelAssociateVlan(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49546: Verify the number of labels that can be associated with VLAN
    author: ytan
    """
    def test_vlan_number_label_associate_vlan(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure 100 VLAN interfaces on the ECVA and ECVB with 50 LAN and 50 WAN interfaces')
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=self.max_vlan-50, start=131, appliance="spb")
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=50, start=181, appliance="spb")

        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan2", num=self.max_vlan-50, start=2, appliance="spa")
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan2", num=50, start=52, appliance="spa")

        self.test_vlans_wan = [52,53,54,55,56,78,79,80,90,91,92,93,94,95,99]
        #self.test_vlans_wan = [random.randint(52, 65), random.randint(66, 80), random.randint(81, 99)]

        self.configureVLANOnTGWanEM(self.wanemsession, num=50, start=181, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=50, start=52, interface_name="eth1")

        self.step.genStep('2. Associate all the LAN interfaces with a common Label.')
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        # overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
        #                 "match": {"interfaceLabel": '6'},
        #                 "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
        #                 "wanPorts": {"primary": map(lambda x: self.wan_labels["MPLS%d" % x], self.test_vlans_wan), "backup": []},
        #                 "bondingPolicy": self.bonding_policy,
        #                 "useBackupOnBrownout": False, "trafficClass": "1",
        #                 "tunnelUsagePolicy": {},
        #                 "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
        #                 "internetPolicy": {"policyList": ["backhaul_via_overlay"],
        #                                    "localBreakout": {"backup": [], "primary": []}}}
        # self.createOverlay(overlay_data)

        self.bonding_policy = "1"
        self.bonding_policy1 = "2"
        self.bonding_policy2 = "3"
        self.ol_name = "ol_yotan"
        self.ol_name1 = "ol_nithya"
        self.ol_name2 = "ol_nithya2"
        self.test_vlans_wan =  [52,53,54,55,56,78,79,80,90,91,92,93,94,95,99]
        self.test_vlans_wan1 = [57,58,59,60,61,70,71,72,73,74,75,76,77,50,51]
        self.test_vlans_wan2 = [62,64,65,66,67,68,81,82,83,84,85,86,87,88,89]
        overlay_data = [{"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": '6'},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}},
                        {"name": self.ol_name1, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": '6'},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan1], "backup": []},
                        "bondingPolicy": self.bonding_policy1,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}},
                        {"name": self.ol_name2, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": '6'},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan2], "backup": []},
                        "bondingPolicy": self.bonding_policy2,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}]

        self.createOverlay(overlay_data)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(30)
        self.step.genStep("3. Create a BIO with 'Appliance ACL' as match traffic and respective WAN bonding policy.")
        #self.test_vlans_wan = [random.randint(52, 65), random.randint(66, 80), random.randint(81, 99)]
        #self.test_vlans_wan = [52,53,54,55,56,78,79,80,90,91,92,93,94,95,99]
        self.acl_name = "acl_yotan"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        overlay_data =  [{"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}},
                         {"name": self.ol_name1, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                          "match": {"acl": self.acl_name},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan1], "backup": []},
                          "bondingPolicy": self.bonding_policy1,
                          "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {},
                          "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                          "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"backup": [], "primary": []}}},
                         {"name": self.ol_name2, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                          "match": {"acl": self.acl_name},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan2], "backup": []},
                          "bondingPolicy": self.bonding_policy2,
                          "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {},
                          "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                          "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"backup": [], "primary": []}}}]

        self.createOverlay(overlay_data)

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(30)
        #self.test_vlans_wan = [random.randint(52, 65), random.randint(66, 80), random.randint(81, 99)]
        #self.test_vlans_wan = [52,53,54,55,56,78,79,80,90,91,92,93,94,95,99]
        self.step.genStep("4. Create a BIO with 'Overlay ACL' as match traffic and respective WAN bonding policy.")
        #overlay_acl = "{\"data\":{\"Overlay_aaa\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_acl1 = "{\"data\":{\"Overlay_ol_yotan\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_acl2 = "{\"data\":{\"Overlay_ol_nithya\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_acl3 = "{\"data\":{\"Overlay_ol_nithya2\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_data =  [{"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                          "match": {"overlayAcl": overlay_acl1},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan], "backup": []},
                          "bondingPolicy": self.bonding_policy,
                          "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {},
                          "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                          "wanDscp": "be",
                          "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"backup": [], "primary": []}}},
                         {"name": self.ol_name1, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                          "match": {"overlayAcl": overlay_acl2},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan1], "backup": []},
                          "bondingPolicy": self.bonding_policy1,
                          "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {},
                          "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                          "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"backup": [], "primary": []}}},
                         {"name": self.ol_name2, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                          "match": {"overlayAcl": overlay_acl3},
                          "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                          "wanPorts": {"primary": [self.wan_labels["MPLS%d" % x] for x in self.test_vlans_wan2], "backup": []},
                          "bondingPolicy": self.bonding_policy2,
                          "useBackupOnBrownout": False, "trafficClass": "1",
                          "tunnelUsagePolicy": {},
                          "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                          "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                             "localBreakout": {"backup": [], "primary": []}}}]

        # overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
        #                 "match": {"overlayAcl": overlay_acl},
        #                 "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
        #                 "wanPorts": {"primary": map(lambda x: self.wan_labels["MPLS%d" % x], self.test_vlans_wan), "backup": []},
        #                 "bondingPolicy": self.bonding_policy,
        #                 "useBackupOnBrownout": False, "trafficClass": "1",
        #                 "tunnelUsagePolicy": {},
        #                 "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
        #                 "wanDscp": "be",
        #                 "internetPolicy": {"policyList": ["backhaul_via_overlay"],
        #                                    "localBreakout": {"backup": [], "primary": []}}}
        self.createOverlay(overlay_data)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

        self.step.genStep('3. Associate all the WAN interfaces with common label.')

        self.step.genStep('4. Associate the WAN interfaces with a unique label.')

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data[0])
        self.ol_id1 = self.gmsrest.addOverlay(overlay_data[1])
        self.ol_id2 = self.gmsrest.addOverlay(overlay_data[2])
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        time.sleep(20)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id1)
        time.sleep(20)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id2)
        time.sleep(60)
        self.step.genStep("Verify 48 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=48, loops=40, interval=20)

    def addInterfaceLabels(self):
        set_labels = {
            "wan": {
                "1": {
                    "name": "MPLS",
                    "active": True,
                    "topology": 0
                },
                "2": {
                    "name": "Internet",
                    "active": True,
                    "topology": 0
                },
                "3": {
                    "name": "LTE",
                    "active": True,
                    "topology": 0
                }
            },
            "lan": {
                "4": {
                    "name": "Voice",
                    "active": True,
                    "topology": 0
                },
                "5": {
                    "name": "Data",
                    "active": True,
                    "topology": 0
                }
            }
        }
        for i in range(6, 56):
            set_labels["lan"][str(i)] = {"name": "Data" + str(i - 6), "active": True, "topology": 0}
        for i in range(56, 106):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 6), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.step.genInfo(json.dumps(self.b_deployment))
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.wanemsession = createWanemCliSession()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, appliance="spa"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    if start == 181:
                        wan_label_index = i - 181 + 56
                    else:
                        wan_label_index = i - 52 + 56
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if interface_name.startswith("lan"):
                        vlan_next = ""
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": "6" if interface_name.startswith("lan") else str(wan_label_index),
                        "maxBW": {} if interface_name.startswith("lan") else {"outbound": "4000"},
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance=="spb" else self.sps[0])
        return ret


    def tearDown_Case(self):
        #self.gmsrest.renameInterfaceLabels()
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.gmsrest.renameInterfaceLabels()
