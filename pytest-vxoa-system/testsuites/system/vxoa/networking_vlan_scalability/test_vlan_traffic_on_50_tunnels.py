import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_50_tunnels,
    pytest.mark.skip()
]
class TestVlanTrafficOn50Tunnels(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49534: Verify the stability when 50 tunnels are established with VLANs and traffic is through all the tunnels for long hours
    author: ytan
    """
    def test_vlan_traffic_on_50_tunnels(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 50 VLAN LAN interfaces and 50 VLAN WAN interfaces with unique "label" on ECVA and ECVB.')
        self.configureSubInterfaceFromApplianceA(self.a_deployment, num=self.max_vlan/2, start=2, appliance_name="spa")
        self.configureSubInterfaceFromApplianceC(self.b_deployment, num=self.max_vlan/2, start=131, appliance_name="spb")

        self.spsessions[0].execute("no cli session paging enable")

        # self.vrs = createSpecificVRInfo(["autovls-vr1", "autovls-vr2"])
        # self.step.genInfo("Configure vlan on VR1")
        # self.configVLANOnVR(self.vrs[0]['vr_sess'], num=50, start=52, interface_name="GigabitEthernet3")
        # self.step.genInfo("Configure vlan on VR2")
        # self.configVLANOnVR(self.vrs[1]['vr_sess'], num=50, start=2, interface_name="GigabitEthernet2")

        self.step.genInfo("Configure vlan on wanem")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan/2, start=131+self.max_vlan/2, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan/2, start=self.max_vlan/2+2, interface_name="eth1")
        self.step.genInfo("Configure vlan on tgb")
        self.configureVLANOnTGWanEM(self.tgs[1]["tgsess"], num=self.max_vlan/2, start=131, interface_name="eth1", target="tg")
        self.step.genInfo("Configure vlan on tga")
        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=self.max_vlan/2, start=2, interface_name="eth3", target="tg")

        self.step.genStep("2. Create 4 BIOs with 'Overlay/Appliance ACL' to match all the LAN interfaces traffic and respective WAN bonding policy to cover all the WAN labels (10 per BIOs).")

        self.ips = [random.randint(2,11),random.randint(12, 21),random.randint(22, 31),random.randint(32, 41)]
        for i in range(4):
            self.acl_name = "acl_yotan%d" % i
            self.ol_name = "ol_yotan%d" % i

            for spsession in self.spsessions:
                spsession.execute("no access-list %s" % self.acl_name)
                spsession.execute("access-list %s 10 permit matchstr either_ip:10.21.%d.20/32" % (self.acl_name, self.ips[i]))
            overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                            "match": {"acl": self.acl_name},
                            "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                            "wanPorts": {"primary": [str(x) for x in range(56 + i * 10, 56 + i * 10 + 10)], "backup": []},
                            "bondingPolicy": self.bonding_policy,
                            "useBackupOnBrownout": False, "trafficClass": "1",
                            "tunnelUsagePolicy": {},
                            "boostTraffic": False, "overlayFallbackOption": "3", "lanDscp": "trust-lan",
                            "wanDscp": "be",
                            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                               "localBreakout": {"backup": [], "primary": []}}}
            self.createOverlay(overlay_data)

        self.step.genStep("Verify 44 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=44, loops=20, interval=20)
        self.step.genStep("3. From traffic generators initiate traffic matching the VLAN Interface IPs and the Overlay/Underlays from ECVA to ECVB.")
        self.step.genStep("4. Monitor the traffic simulation for long hours")
        self.checkTraffic()

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start + num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def configureRouteOnWanEM(self, session, num=50, start=131, interface="eth1"):
        for i in range(start, start + num):
            self.step.genInfo("ip route add 10.21.%d.0/24 via 10.21.%d.10 dev %s.%d" % (i, i, interface, i))
            output = session.execute("ip route add 10.21.%d.0/24 via 10.21.%d.10 dev %s.%d" % (i, i, interface, i))
            self.step.genInfo(output)

    def checkTraffic(self):
        for i in self.ips:
            pos = i - 2
            self.tgs[0]["tgsess"].execute("ip route add 10.21.%d.20/32 via 10.21.%d.10 dev eth3.%d" % ((131+pos), i, i))
            self.tgs[1]["tgsess"].execute("ip route add 10.21.%d.20 via 10.21.%d.10 dev eth1.%d" % (i, (131 + pos), (131 + pos)))
        self.tgs[1]["tgsess"].execute("killall -9 ping", timeout=20)
        for i in self.ips:
            pos = i - 2
            self.step.genInfo("Run: nohup ping 10.21.%d.20 -I eth1.%d > /tmp/ping_vlan_%d &" % (i, (131 + pos), i))
            self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.20 -I eth1.%d > /tmp/ping_vlan_%d &" % (i, (131 + pos), i), timeout=5)
            time.sleep(3)
        time.sleep(100)
        self.step.genInfo("Verify flow with %s and vlan ip" % self.tb_para["tgb-eth1"])
        count = 0
        for num, i in enumerate(self.ips):
            ol_name = "ol_yotan%d" % num
            pos = i - 2
            for j in range(30):
                json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=["10.21.%d.20" % (131 + pos), "10.21.%d.20" % i])
                if json_data != {}:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    assert_true(ol_name in json_data["Tx Action"])
                    count = count + 1
                    break
                else:
                    self.step.genInfo("No traffic for vlan %d for loop times: %d" % (i,j))
                    time.sleep(10)
        self.step.genInfo("There is total %d traffic." % count)
        assert_true(count == len(self.ips))
        self.tgs[1]["tgsess"].execute("killall -9 ping")

    def verifyTrafficForLan0(self, start, end):
        self.tgs[1]["tgsess"].execute("killall -9 ping", timeout=20)
        for i in range(start, end):
            self.step.genInfo("Run: ping 10.21.%d.254 > /tmp/ping_vlan_%d" % (i, i))
            self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.254 > /tmp/ping_vlan_%d &" % (i, i), timeout=5)
            time.sleep(3)

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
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
        # self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        # self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        # self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        # self.wanemsession.execute("service network restart", timeout=100)
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vrs = createSpecificVRInfo(["autovls-vr1", "autovls-vr2"])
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
            set_labels["lan"][str(i)]={"name": "Data" + str(i-6), "active": True, "topology": 0 }
        for i in range(56, 106):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 56), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configVR(self, session, num=50, start=131):
        session.execute("configure terminal")
        for i in range(start, start + num):
            session.execute(("ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % i)
        session.execute("end")
        session.execute("write mem")

    def configureSubInterfaceFromApplianceA(self, json_data, num=50, start=131, appliance_name="spa"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] in ["lan0", "wan0"]:
                mIf["applianceIPs"][0]["label"] = ''
            if mIf['ifName'] == "lan2":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.20" % i
                    else:
                        vlan_next = ""
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i - start)],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan2":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start + num, start + num + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.1" % i
                    else:
                        vlan_next = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": True,
                        "lanSide": False,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.wan_labels["MPLS" + str(i - start - num)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def configureSubInterfaceFromApplianceC(self, json_data, num=50, start=131, appliance_name="spa"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == "lan0":
                mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][0]]
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if appliance_name == "spa":
                        vlan_next = "10.21.%d.254" % i
                    else:
                        vlan_next = ""
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next,
                        "wanSide": False,
                        "lanSide": True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i - start)],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan0":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
                for i in range(start + num, start + num + num):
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
                        "wanNexthop": vlan_next,
                        "wanSide": True,
                        "lanSide": False,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.wan_labels["MPLS" + str(i - start - num)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def unConfigVR(self, session, num=50, start=131):
        session.execute("configure terminal")
        for vlan in range(start, start + num):
            self.step.genInfo(("Execute on VR1: no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan)
            session.execute(("no ip route 10.21.%d.0 255.255.255.0 " + lab_credentials.get('ip_1402')) % vlan)
        session.execute("end")
        session.execute("write")

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        self.tgs[1]["tgsess"].execute("killall -9 ping")
        # self.vrs = createSpecificVRInfo(["autovls-vr1", "autovls-vr2"])
        # self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=50, start=52, interface_name="GigabitEthernet2")
        # self.unConfigVLANOnVR(self.vrs[1]['vr_sess'], num=50, start=2, interface_name="GigabitEthernet3")
        # self.unConfigVR(self.vrs[0]['vr_sess'], num=50, start=52)
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.tgs[1]["tgsess"], interface_name="eth1")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.renameInterfaceLabels()
