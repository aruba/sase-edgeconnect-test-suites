import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_100_vlan_lan_different_label
]
class TestVlanTrafficOn100VlanLanDifferentLabel(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49528: Verification of data traffic over 100 VLANs configured using different LAN labels
    author: ytan
    """
    def test_vlan_traffic_on_100_vlan_lan_different_label(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 100 VLAN LAN interfaces with label none on ECVA and ECVB.')
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=self.max_vlan, start=131)
        self.spsessions[0].execute("no cli session paging enable")
        self.tgs[0]["tgsess"].execute(("ip route del default via " + lab_credentials.get('ip_0513') + " dev eth0"))
        self.tgs[0]["tgsess"].execute(("ip route add default via " + lab_credentials.get('ip_1414') + " dev eth1"))

        time.sleep(5)
        self.step.genStep("2. Create a BIO with 'LAN port' as match traffic and respective WAN bonding policy. ")
        self.deployment_mod = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000, "ecTier": "",
      "ecTierBW": 0},
                          "haIf": ""},
            "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                {"ip": (lab_credentials.get('ip_1410')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1411')), "wanSide": False, "lanSide": True,
                 "dhcp": False, "harden": 0, "behindNAT": "none", "label": self.lan_labels[self.drive_data['lan_labels'][0]], "maxBW": {}, "zone": 0, "comment": ""}]},
                        {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                         "applianceIPs": [
                             {"ip": (lab_credentials.get('ip_1406')), "mask": "24", "subif": None,
                              "wanNexthop": (lab_credentials.get('ip_1408')), "wanSide": True,
                              "lanSide": False, "dhcp": False, "harden": 0,
                              "behindNAT": "none", "label": self.wan_labels[self.drive_data['wan_labels'][0]],
                              "maxBW": {"outbound": "4000"}, "zone": 0,
                              "comment": ""}]}], "dpRoutes": []}
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_mod, self.sps[0])

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}
        self.createOverlay(overlay_data)
        self.checkTraffic()

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep("3. Create a BIO with 'Appliance ACL' as match traffic and respective WAN bonding policy.")
        self.acl_name = "acl_yotan"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}

        self.createOverlay(overlay_data)
        self.checkTraffic()

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep("4. Create a BIO with 'Overlay ACL' as match traffic and respective WAN bonding policy.")
        # {
        #     "overlayAcl": "{\"data\":{\"Overlay_ol_yotan\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}
        overlay_acl = "{\"data\":{\"Overlay_ol_yotan\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"
        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"overlayAcl": overlay_acl},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                        "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}
        self.createOverlay(overlay_data)
        self.checkTraffic()

    def checkTraffic(self):
        self.verifyTrafficForLan0(131, 200)
        self.step.genInfo("Verify flow with %s and 10.21.%d.20" % (self.tb_para["tga-eth1"], self.vlan))
        for i in range(10):
            json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tga-eth1"], "10.21.%d.20" % self.vlan])
            if json_data != {}:
                json_data = json_data['General']['Route']
                self.step.genInfo(json_data)
                assert_true("to_autovls" in json_data["Tx Action"])
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(i < 9)
        self.tgs[0]["tgsess"].execute("killall -9 ping")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.%d" % self.vlan)

    def verifyTrafficForLan0(self, start, end):
        self.tgs[0]["tgsess"].execute("killall -9 ping", timeout=20)
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth1")

        self.vlan = random.randint(start, end)
        self.vrs = createSpecificVRInfo(["autovls-vr2"])
        self.configVR(self.vrs[0]['vr_sess'])
        self.tgs[0]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (self.vlan, self.vlan))
        self.tgs[0]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (self.vlan, self.vlan))
        self.tgs[0]["tgsess"].execute("ip route add %s/32 via 10.21.%d.10 dev eth1.%d" % (self.tb_para["tga-eth1"], self.vlan, self.vlan))
        self.tgs[0]["tgsess"].execute("nohup ping %s -c 100000 -I eth1.%d &" % (self.tb_para["tga-eth1"], self.vlan), timeout=5)
        time.sleep(5)

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vrs = createSpecificVRInfo(["autovls-vr2"])
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"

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
        for i in range(6, 106):
            set_labels["lan"][str(i)]={"name": "Data" + str(i-6), "active": True, "topology": 0 }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configVR(self, session):
        session.execute("configure terminal")
        session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1410')) % self.vlan)
        session.execute("end")
        session.execute("write mem")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next if interface_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i-start)],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan0":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.gmsrest.renameInterfaceLabels()
        self.tgs[0]["tgsess"].execute("killall -9 ping")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.%d" % self.vlan)

