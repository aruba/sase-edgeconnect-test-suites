import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_50_vlan_wan_different_label,
    pytest.mark.skip()
]
class TestVlanTrafficOn50VlanWanDifferentLabel(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49530: Verification of data traffic over 50 VLANs configured using different WAN labels
    author: ytan
    """
    def test_vlan_traffic_on_50_vlan_wan_different_label(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=131, interface_name="GigabitEthernet3")
        self.step.genStep('1. Create 50 VLAN WAN interfaces with different MPLS labels on primary link and with label "none" on all other interfaces.')
        self.configureVlanOnWanem(num=50, start=131)
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=50, start=131)
        self.spsessions[0].execute("no cli session paging enable")

        time.sleep(5)
        self.step.genStep('2. Create five BIOs with a match traffic and WAN bonding policy with primary link comprising of 10 labels each "MPLS" between ECVA and ECVB. ')

        self.createOverlayAndVerifyTraffic()

    def configVR(self, session, vlan):
        session.execute("configure terminal")
        session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan)
        session.execute("end")
        session.execute("write")

    def configureVlanOnWanem(self, num=50, start=131):
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        output = self.wanemsession.execute(("ip route | grep " + lab_credentials.get('ip_1434')))
        lines = output.splitlines()
        for line in lines:
            self.wanemsession.execute("ip route del %s" % line)

        for i in range(start, start+num):
            output = self.wanemsession.execute("ip route | grep 10.21.%d.10" % i )
            if output.strip() != "":
                self.wanemsession.execute("ip route del %s" % output)
            self.wanemsession.execute("ip link add link eth2 name eth2.%d type vlan id %d" % (i, i))
            self.wanemsession.execute(("ifconfig eth2.%d 10.21.%d.1 netmask 255.255.255.0") % (i, i))

    def createOverlayAndVerifyTraffic(self):
        for i in range(6, 10):
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            vlan = 131 + i - 6
            self.configVR(self.vrs[0]['vr_sess'], vlan)
            self.deployment_mod = {
                "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                              "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                              "inline": True,
                              "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000,"ecTier": "",
      "ecTierBW": 0},
                              "haIf": ""},
                "modeIfs": [{"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1410')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1411')), "wanSide": False,
                     "lanSide": True,
                     "dhcp": False, "harden": 0, "behindNAT": "none",
                     "label": self.lan_labels[self.drive_data['lan_labels'][0]], "maxBW": {}, "zone": 0, "comment": ""}]},
                            {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan",
                             "applianceIPs": [
                                 {"ip": (lab_credentials.get('ip_1406')), "mask": "24", "subif": None,
                                  "wanNexthop": (lab_credentials.get('ip_1408')), "wanSide": True,
                                  "lanSide": False, "dhcp": False, "harden": 0,
                                  "behindNAT": "none", "label": str(i),
                                  "maxBW": {"outbound": "4000"}, "zone": 0,
                                  "comment": ""}]}], "dpRoutes": []}
            ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_mod, self.sps[0])

            overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                            "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                            "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                            "wanPorts": {"primary": [str(i)], "backup": []},
                            "bondingPolicy": self.bonding_policy,
                            "useBackupOnBrownout": False, "trafficClass": "1",
                            "tunnelUsagePolicy": {},
                            "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan", "wanDscp": "be",
                            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                               "localBreakout": {"backup": [], "primary": []}}}
            self.ol_id = self.gmsrest.addOverlay(overlay_data)
            time.sleep(10)
            self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

            self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

            self.step.genStep("3. From tga initiate traffic matching the Overlay to tgb on ECVB")
            self.step.genInfo("Verify flow with %s and %s" % (self.tb_para["tga-eth1"], self.tb_para["tgb-eth1"]))
            self.tgs[0]["tgsess"].execute("nohup ping %s &"  % self.tb_para["tga-eth1"])
            for i in range(15):
                json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tga-eth1"],  self.tb_para["tgb-eth1"]])
                self.spsessions[0].execute("show active-flows")
                if json_data != {}:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if self.ol_name in json_data["Tx Action"]:
                        break
                    else:
                        time.sleep(10)
                else:
                    time.sleep(10)
            assert_true(i < 9)
            self.tgs[0]["tgsess"].execute("killall -9 ping")
            self.spsessions[0].execute("active-flows reset-all")
            time.sleep(5)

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
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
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
        for i in range(6, 56):
            set_labels["wan"][str(i)]={"name": "MPLS" + str(i-6), "active": True, "topology": 0 }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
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
                        "label": self.wan_labels["MPLS" + str(i-start)],
                        "maxBW": {"outbound":4000}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "lan0":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.gmsrest.renameInterfaceLabels()
        self.tgs[0]["tgsess"].execute("killall -9 ping")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")

