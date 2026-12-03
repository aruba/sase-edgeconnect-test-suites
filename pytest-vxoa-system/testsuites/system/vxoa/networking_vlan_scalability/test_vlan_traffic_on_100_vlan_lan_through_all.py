import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_traffic_on_100_vlan_lan_through_all
]
class TestVlanTrafficOn100VlanLanThroughAll(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49533: Verify the appliance stability when traffic is sent through all 100 VLANs of LAN interface
    author: ytan
    """
    def test_vlan_traffic_on_100_vlan_lan_through_all(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Create 100 VLAN LAN interfaces with unique "label" on ECVA and ECVB.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan2", num=self.max_vlan, start=2, appliance_name="spa")
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=self.max_vlan, start=131, appliance_name="spb")
        self.spsessions[0].execute("no cli session paging enable")

        # self.vrs = createSpecificVRInfo(["autovls-vr2"])
        # self.configVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=2, interface_name="GigabitEthernet2")
        self.configVlanOnTG(num=self.max_vlan, start=2)
        self.configVlanOnTG(num=self.max_vlan, start=131, tg_index=1)
        self.configureRouteOnTg()

        self.step.genStep("2. Create BIOs with 'Overlay / Appliance ACL' to match all the LAN interfaces traffic and respective WAN bonding policy. ")
        # self.vrs = createSpecificVRInfo(["autovls-vr1"])
        # self.configVRForTunnel(self.vrs[0]['vr_sess'])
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
        self.step.genStep("3. From traffic generators initiate traffic matching all the VLAN Interface IPs and the Overlay from ECVA to ECVB.")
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

    def configureRouteOnTg(self):
        for i in range(2,102):
            self.tgs[1]["tgsess"].execute("ip route add 10.21.%d.20/32 via 10.21.%d.10" % (i, i + 129))
            self.tgs[0]["tgsess"].execute("ip route add 10.21.%d.20/32 via 10.21.%d.10" % (i + 129, i))

    def configVlanOnTG(self, num=100, start=131, tg_index=0):
        for vlan in range(start, start + num):
            if tg_index == 0:
                self.tgs[tg_index]["tgsess"].execute("ip link add link eth3 name eth3.%d type vlan id %d" % (vlan, vlan))
                self.tgs[tg_index]["tgsess"].execute(("ifconfig eth3.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))
            else:
                self.tgs[tg_index]["tgsess"].execute("ip link add link eth1 name eth1.%d type vlan id %d" % (vlan, vlan))
                self.tgs[tg_index]["tgsess"].execute(("ifconfig eth1.%d 10.21.%d.20 netmask 255.255.255.0") % (vlan, vlan))

    def unConfigVlanOnTG(self, num=100, start=131, tg_index=0):
        for vlan in range(start, start + num):
            if tg_index == 0:
                self.tgs[tg_index]["tgsess"].execute("ip link del eth3.%d" % vlan)
            else:
                self.tgs[tg_index]["tgsess"].execute("ip link del eth1.%d" % vlan)

    def checkTraffic(self):
        self.verifyTrafficForLan0(2, 72)
        time.sleep(100)
        self.step.genInfo("Verify flow")
        count = 0
        x = 71
        for i in range(2, x+1):
            for j in range(30):
                json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=["10.21.%d.20" % i, "10.21.%d.20" % (i+129)])
                if json_data != {}:
                    json_data = json_data['General']['Route']
                    self.step.genInfo(json_data)
                    if self.ol_name in json_data["Tx Action"]:
                        count = count + 1
                        break
                else:
                    self.step.genInfo("No traffic for vlan %d for loop times: %d" % (i,j))
                    time.sleep(10)
            if j==29:
                break
        self.step.genInfo("There is total %d traffic." % count)
        assert_true(count == self.max_vlan)
        self.tgs[1]["tgsess"].execute("killall -9 ping")

    def verifyTrafficForLan0(self, start, end):
        self.tgs[1]["tgsess"].execute("killall -9 ping", timeout=20)
        for i in range(start, end):
            self.step.genInfo("Run: ping 10.21.%d.20 > /tmp/ping_vlan_%d" % (i, i))
            self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.20 > /tmp/ping_vlan_%d &" % (i, i), timeout=5)
            time.sleep(3)

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)
        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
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

    def configVRForTunnel(self, session):
        session.execute("configure terminal")
        session.execute(("ip route " + lab_credentials.get('ip_1430') + " 255.255.255.0 " + lab_credentials.get('ip_1402')))
        session.execute("end")
        session.execute("write mem")

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, appliance_name="spb"):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                if appliance_name == "spb":
                    mIf["applianceIPs"][0]["label"] = self.lan_labels[self.drive_data['lan_labels'][1]]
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
                        "wanNexthop": vlan_next if appliance_name.startswith("wan") else "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.lan_labels["Data" + str(i - start)],
                        "maxBW": {"outbound": "4000"}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            elif mIf['ifName'] == "wan0" and appliance_name == "spb":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
            elif mIf['ifName'] == "wan2" and appliance_name == "spa":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][0]]
            elif mIf['ifName'] == "wan0" and appliance_name == "spa":
                mIf["applianceIPs"][0]["label"] = self.wan_labels[self.drive_data['wan_labels'][1]]

        self.step.genInfo("Add total vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1] if appliance_name.startswith("spb") else self.sps[0])
        return ret

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        self.unConfigVlanOnTG(num=self.max_vlan, start=2)
        self.unConfigVlanOnTG(num=self.max_vlan, start=131, tg_index=1)
        self.gmsrest.renameInterfaceLabels()
        # self.vrs = createSpecificVRInfo(["autovls-vr2"])
        # self.unConfigVLANOnVR(self.vrs[0]['vr_sess'], num=100, start=2, interface_name="GigabitEthernet2")
        self.tgs[1]["tgsess"].execute("killall -9 ping")

