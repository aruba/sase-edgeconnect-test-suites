import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_multivlan_wan0wan1_single_label
]
class TestVlanMultiVlanWan0Wan1SingleLabel(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49518: Verification of data traffic over multiple VLANs configured on different WAN interfaces with single WAN label
    author: ytan
    """
    def test_vlan_multivlan_wan0wan1_single_label(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep(('1. On ECVA, create VLAN interfaces on WAN0 with VLANIDs 21,22,23,24 and 25 (with ip/mask as ' + lab_credentials.get('ip_1380') + '/24, ' + lab_credentials.get('ip_1482') + '/24)'))
        self.wan_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS + "/wan")
        self.labels = []
        for label_id in self.wan_labels:
            self.labels.append(label_id)

        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="wan0", num=1, start=131)

        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="wan1", num=1, start=141)
        self.wanemsession.execute("ip link add link eth3 name eth3.131 type vlan id 131")
        self.wanemsession.execute(("ifconfig eth3.131 " + lab_credentials.get('ip_1446') + " netmask 255.255.255.0"))

        self.wanemsession.execute("ip link add link eth4 name eth4.141 type vlan id 141")
        self.wanemsession.execute(("ifconfig eth4.141 " + lab_credentials.get('ip_1468') + " netmask 255.255.255.0"))

        output = self.wanemsession.execute("ifconfig")
        self.step.genInfo(output)

        self.step.genStep('2. Create similar VLAN interfaces on ECVB to form the WAN bonding (inclusive of the WANEM configuration).')
        self.deployment_mod = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000,"ecTier": "",
      "ecTierBW": 0},
                          "haIf": ""},
            "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                {"ip": (lab_credentials.get('ip_1410')), "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False, "lanSide": True,
                 "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {}, "zone": 0, "comment": ""}]},
                        {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                                                           "applianceIPs": [
                                                               {"ip": (lab_credentials.get('ip_1406')), "mask": "24", "subif": None,
                                                                "wanNexthop": (lab_credentials.get('ip_1408')), "wanSide": True,
                                                                "lanSide": False, "dhcp": False, "harden": 0,
                                                                "behindNAT": "none", "label": "1",
                                                                "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                "comment": ""}, {"ip": (lab_credentials.get('ip_1407')), "mask": "24", "subif": None,
                                                                "wanNexthop": (lab_credentials.get('ip_1408')), "wanSide": True,
                                                                "lanSide": False, "dhcp": False, "harden": 0,
                                                                "behindNAT": "none", "label": "1",
                                                                "maxBW": {"outbound": "4000"}, "zone": 0,
                                                                "comment": ""} ]}], "dpRoutes": []}
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_mod, self.sps[0])
        self.step.genInfo(ret)

        self.step.genStep('3. Assign each of the WAN sub interfaces with a single WAN label (MPLS).')
        self.step.genStep('4. Create a BIO with match traffic for the LAN traffic (LAN port ACL or appliance ACL or Overlay ACL) with WAN bonding policy using MPLS label.')
        self.createOverlay()

        data = {"nePks":["%s" % self.a_ne]}
        alarm_data = None
        for i in range(20):
            alarm_data = postGmsRestSession("alarm/appliance?view=active&maxAlarms=7000&orderBySeverity=true", data)
            self.step.genInfo(alarm_data)
            if len(alarm_data) > 0:
                if "INTERFACES_WITH_DUPLICATE_LABEL" in str(alarm_data) and "label is assigned to more than one wan" in str(alarm_data):
                    return
                else:
                    time.sleep(5)
            else:
                time.sleep(5)
        assert_true(False, "No related alarm generated on GMS")

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.c_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.orig_deploymentjson_c = copy.deepcopy(self.c_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wanemsession = createWanemCliSession()

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_nexthop = "10.21.%d.1" % i
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "" if interface_name.startswith("lan") else vlan_nexthop,
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.labels[i-start],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

    def createOverlay(self):
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        bonding_policy_map = {"1": "High availability",
                              "2": "High quality",
                              "3": "High throughput",
                              "4": "High efficiency"}
        self.step.genStep("Configure ACL on appliances.")
        self.acl_name = "acl_yotan"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        self.step.genStep("Add and apply Overlay with %s on GMS." % bonding_policy_map[str(self.bonding_policy)])
        self.step.genStep("Add a new overlay '%s' with traffic access policy(acl) set as '%s' and apply it to appliances." % (self.ol_name, self.acl_name))
        wan_labels = self.gmsrest.getWANLabels()

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"], "localBreakout": {"backup": [], "primary": []}}}

        self.ol_id = self.gmsrest.addOverlay(overlay_data)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
        self.wanemsession.execute("ip link delete eth3.131")
        self.wanemsession.execute("ip link delete eth4.141")
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)

