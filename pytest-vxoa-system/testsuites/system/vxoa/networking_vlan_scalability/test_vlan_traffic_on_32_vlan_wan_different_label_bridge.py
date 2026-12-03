import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_32_vlan_wan_different_label_bridge,
    pytest.mark.skip()
]
class TestVlanTrafficOn32VlanWanDifferentLabelBridge(SystemVxoaVLANScalabilityTemp, ChangeApplianceModeHelpers, TestCase):
    """
    VXOA-49532: Verification of data traffic over 32 VLANs in Bridge mode
    author: ytan
    """
    def test_vlan_traffic_on_32_vlan_wan_different_label_bridge(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.max_vlan = 32
        if self.beyond8310:
            self.step.genInfo(("Only support 28 vlans since " + lab_credentials.get('ip_0374')))
            self.max_vlan = 28

        self.step.genStep('1. Configure ECVA & ECVB in IN-LINE-Router mode with 100 VLANs configured in combination of LAN and WAN interfaces with different LAN and WAN labels.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan0", num=self.max_vlan, start=131, appliance_name="spa")
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromApplianceBridge(self.b_deployment, interface_name="bvi0", num=self.max_vlan, start=1, appliance_name="spb")

        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan, start=1, interface_name="eth2")

        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=self.max_vlan, start=131, interface_name="eth2", target="tg")
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.configVLANOnVR(self.vrs[0]['vr_sess'], num=self.max_vlan, start=131, interface_name="GigabitEthernet3")

        self.step.genStep("2. Create multiple BIOs to match the LAN traffic and WAN links and bonding policies.")
        self.index =  [random.randint(6, 15),random.randint(16, 20),random.randint(21, self.max_vlan-1)]
        self.step.genInfo("Will try with %s" % str(self.index))
        self.configVR(self.vrs[0]['vr_sess'])
        self.configWanEm()
        for spsession in self.spsessions:
            self.deleteAcl(spsession)
        for i in self.index:
            self.acl_name = "acl_yotan%d" % i
            self.ol_name = "ol_yotan%d" % i
            vlan_id = i + 131
            for spsession in self.spsessions:
                spsession.execute("no access-list %s" % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr either_ip:10.21.%d.20/32" % (self.acl_name, vlan_id))

            overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                            "match": {"acl": self.acl_name},
                            "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                            "wanPorts": {"primary": [str(i)], "backup": []},
                            "bondingPolicy": self.bonding_policy,
                            "useBackupOnBrownout": False, "trafficClass": "1",
                            "tunnelUsagePolicy": {},
                            "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                            "wanDscp": "be",
                            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                               "localBreakout": {"backup": [], "primary": []}}}

            self.createOverlay(overlay_data)

        self.step.genStep("Verify %d tunnels are applied by overlay on spa." % (len(self.index) * 2))
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=len(self.index) * 2, loops=50, interval=20)

        self.step.genStep("3. Initiate interested traffic from TGA to TGB matching the overlay (and underlay tunnels).")
        for i in self.index:
            vlan_id = i + 131
            #ip route add <redacted-ip>/32 via <redacted-ip> dev eth2.212
            self.tgs[0]["tgsess"].execute("ip route add %s/32 via 10.21.%d.10 dev eth2.%d" % (self.tb_para["tgb-eth1"], vlan_id, vlan_id))
            self.checkTraffic(i)
            self.tgs[0]["tgsess"].execute("ip route del %s/32 via 10.21.%d.10 dev eth2.%d" % (self.tb_para["tgb-eth1"], vlan_id, vlan_id))

        for i in self.index:
            self.acl_name = "acl_yotan%d" % i
            for spsession in self.spsessions:
                spsession.execute("no access-list %s" % self.acl_name)

    def configWanEm(self):
        for i in self.index:
            vlan_id = i - 5 + 130
            self.wanemsession.execute(("ip route add 10.21.%d.10 via " + lab_credentials.get('ip_1404') + " dev eth1") % vlan_id)

    def unConfigWanEm(self):
        for i in self.index:
            vlan_id = i - 5 + 130
            self.wanemsession.execute(("no ip route add 10.21.%d.10 via " + lab_credentials.get('ip_1404') + " dev eth1") % vlan_id)

    def checkTraffic(self, index):
        self.step.genInfo("Run command ping 10.21.%d.20 " % (131 + index))
        self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.20 &" % (131 + index))
        self.step.genInfo("Verify flow with %s and 10.21.%d.20" % (self.tb_para["tgb-eth1"], (131 + index)))
        find = False
        check_value = "ol_yotan%d" % index
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tgb-eth1"], "10.21.%d.20" % (131 + index)])
            if len(flow_data) > 0:
                find = False
                for json_data in flow_data:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if "Rx Action" in list(json_data.keys()) and check_value in json_data["Rx Action"]:
                        find = True
                        break
            if find:
                break
            else:
                self.spsessions[0].execute("show active-flows")
                time.sleep(10)
        assert_true(i < 9, "ol_yotan%d is not in TX Action" % index)
        self.tgs[1]["tgsess"].execute("killall -9 ping")

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def getFlowDetailRestByIPs(self, col=17, val='2401', ips=[], other_app='no'):
        # Get flow details via Rest URL.
        # col: column number
        # val: matched value
        # Return: a dict, flow details
        flows_get = []
        if len(ips) == 0:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower()]
        else:
            flows = [x for x in applianceGet(RestURL.FLOWS, other_app)['flows'] if val.lower() in str(x[col]).lower() and sorted([str(x[9]), str(x[16])]) == sorted(ips)]
        details = {}
        for flow in flows:
            details = {}
            raw_info = applianceGet(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), other_app)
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
            flows_get.append(details)
        return flows_get

    def init(self):
        self.tb_para["tgb-eth1"]=(lab_credentials.get('ip_1418'))
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')

        self.beyond8310 = compareApplianceVersion(self.spsessions[1], (lab_credentials.get('ip_0374')))
        self.max_vlan = 32
        if self.beyond8310:
            self.step.genInfo(("Only support 28 vlans since " + lab_credentials.get('ip_0374')))
            self.max_vlan = 28

        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.orig_deploymentjson_b = copy.deepcopy(self.b_deployment)
        self.orig_deploymentjson_a = copy.deepcopy(self.a_deployment)
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.addInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"

        self.step.genStep("0. Change spc to bridge mode before testing")
        self.changeApplianceTo(spsession=self.spsessions[1], tgsession=self.tgs[1]['tgsess'], dest_mode="bridge")
        session.waitForAppliancesToReboot([self.spsessions[1]])
        self.step.genStep("Wait 30 seconds to reboot spc")
        time.sleep(30)
        self.step.genStep("Regain appliance session")
        self.spsessions[1].close()
        self.spsessions[1] = ApplianceSession(self.sps[1])

        self.sys_mode = getSystemMode(self.spsessions[1])
        assert_true(self.sys_mode == 'bridge', 'Switch to bridge failed')

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start+num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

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
        for i in range(6, 6+self.max_vlan):
            set_labels["wan"][str(i)]={"name": "MPLS" + str(i-6), "active": True, "topology": 0 }
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configVR(self, session):
        session.execute("configure terminal")
        for vlan in self.index:
            vlan_ip = vlan - 5
            self.step.genInfo(("Execute on VR1: ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
            session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
        session.execute("end")
        session.execute("write")

    def unConfigVR(self, session):
        session.execute("configure terminal")
        for vlan in self.index:
            vlan_ip = vlan - 5
            self.step.genInfo(("Execute on VR1: no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
            session.execute(("no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan_ip)
        session.execute("end")
        session.execute("write")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="wan0", num=100, start=131, appliance_name="spc"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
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
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "lan0":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def tearDown_Case(self):
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth2")
        self.unConfigWanEm()
        self.changeApplianceTo(spsession=self.spsessions[1], tgsession=self.tgs[1]['tgsess'], dest_mode="inline")
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        #self.changeApplianceTo(spsession=self.spsessions[1], tgsession=self.tgs[1]['tgsess'], dest_mode="inline")
        session.waitForAppliancesToReboot([self.spsessions[1]])
        self.step.genStep("Wait 30 seconds to reboot spc")
        time.sleep(30)
        self.step.genStep("Regain appliance session")
        self.spsessions[2].close()
        self.spsessions[2] = ApplianceSession(self.sps[1])

        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
        self.tgs[1]["tgsess"].execute("killall -9 ping")
        self.vrs = createSpecificVRInfo(["autovls-vr1"])
        self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=self.max_vlan, start=131, interface_name="GigabitEthernet3")
        self.unConfigVR(self.vrs[0]['vr_sess'])


