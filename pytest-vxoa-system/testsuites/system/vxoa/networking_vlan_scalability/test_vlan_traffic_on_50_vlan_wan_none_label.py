import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_50_vlan_wan_none_label,
    pytest.mark.skip()
]
class TestVlanTrafficOn50VlanLabel(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49529: Verification of data traffic over 50 VLANs configured using single WAN label
    author: ytan
    """
    def test_vlan_traffic_on_50_vlan_wan_none_label(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 50 VLAN WAN interfaces with one MPLS label on primary link and with label "none" on all other interfaces.')
        self.configureVlanOnWanem(interface_name="eth2", num=50, start=131)
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=50, start=131)

        self.spsessions[0].execute("no cli session paging enable")

        time.sleep(5)
        self.step.genStep("2. Create a BIO with a match traffic and WAN bonding policy with primary link as 'MPLS' between ECVA and ECVB. ")
        self.deployment_mod = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000,"ecTier": "",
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

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genStep("3. From Tgs initiate traffic matching the Overlay, Underlay and passthrough (to wanem).")
        self.acl_name = "acl_yotan"
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)
        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"interfaceLabel": self.lan_labels[self.drive_data['lan_labels'][0]]},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [self.wan_labels[self.drive_data['wan_labels'][0]]], "backup": []},
                        "bondingPolicy": self.bonding_policy,
                        "useBackupOnBrownout": False, "trafficClass": "1",
                        "tunnelUsagePolicy": {},
                        "boostTraffic": False, "overlayFallbackOption": "1", "lanDscp": "trust-lan", "wanDscp": "be",
                        "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                           "localBreakout": {"backup": [], "primary": []}}}

        self.createOverlay(overlay_data)
        self.checkTraffic()

    def configureVlanOnWanem(self, interface_name="eth3", num=50, start=131):
        for vlan in range(start, start + num):
            self.wanemsession.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, vlan, vlan))
            self.wanemsession.execute(("ifconfig %s.%d 10.21.%d.1 netmask 255.255.255.0") % (interface_name, vlan, vlan))

    def unconfigureVlanOnWanem(self, interface_name="eth2", num=50, start=131):
        for vlan in range(start, start + num):
            self.wanemsession.execute("ip link delete %s.%d" % (interface_name, vlan))

    def checkTraffic(self):
        self.step.genInfo("Verify flow with %s and %s" % (self.tb_para["tga-eth1"], self.tb_para["tgb-eth1"]))
        self.tgs[0]["tgsess"].execute("nohup ping %s &" % self.tb_para["tga-eth1"])
        for i in range(10):
            json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tga-eth1"], self.tb_para["tgb-eth1"]], sps=self.sps[1])
            if json_data != {}:
                json_data = json_data['General']['Route']
                self.step.genInfo(json_data)
                assert_true(self.ol_name in json_data["Tx Action"])
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(i < 9)
        self.tgs[0]["tgsess"].execute("killall -9 ping")

        vlan_id = random.randint(131, 180)
        self.tgs[0]["tgsess"].execute("nohup ping 10.21.%d.1 &" % vlan_id)
        for i in range(10):
            json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=["10.21.%d.1" % vlan_id, self.tb_para["tgb-eth1"]], sps=self.sps[1])
            if json_data != {}:
                json_data = json_data['General']['Route']
                self.step.genInfo(json_data)
                assert_true("pass-through" in json_data["Tx Action"])
                break
            else:
                self.spsessions[2].execute("show active-flows")
                time.sleep(10)
        assert_true(i < 9)
        self.tgs[0]["tgsess"].execute("killall -9 ping")

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)
        time.sleep(10)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], sps=None):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows = []
        if len(ips) == 0:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGetBySp(RestURL.FLOWS, sps)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sps)
            for info in raw_info:
                for tab in list(info.keys()):
                    tab = str(tab).strip()
                    details[tab] = {}
                    for sec in list(info[tab].keys()):
                        sec = str(sec).strip()
                        details[tab][sec] = {}
                        for dtl in info[tab][sec]:
                            for key in list(dtl.keys()):
                                details[tab][sec][str(key).strip()] = ' '.join(
                                    str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def init(self):
        self.tg_names = ["autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vrs = createSpecificVRInfo(["autovls-vr2"])
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth1")

    def configVR(self, session):
        session.execute("configure terminal")
        session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1410')) % self.vlan)
        session.execute("end")
        session.execute("write mem")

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
                        "label": "",
                        "maxBW": {"outbound": "4000"}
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
        self.unconfigureVlanOnWanem()
        self.tgs[0]["tgsess"].execute("killall -9 ping")
        self.tgs[0]["tgsess"].execute("ip link delete eth1.%d" % self.vlan)

