import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
import UpgradeAppliance
import appliancehelper
from testsuites.system.common.system_helpers import ChangeApplianceModeHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_system_long_hours,
    pytest.mark.skip()
]
class TestVlanSystemLongHours(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49540: With all the supported VLANs configured on the appliances and traffic is processed for long hours verify that appliance does not leak memory and CPU usage does not reach high levels
    author: ytan
    """
    def test_vlan_system_long_hours(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep('1. Configure ECVA with 100 VLAN interfaces, 50 on LAN and 50 on WAN interfaces assigned to unique LAN and WAN labels.')
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="lan0", num=50, start=1, sps=self.sps[1])
        self.b_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.configureSubInterfaceFromAppliance(self.b_deployment, interface_name="wan0", num=self.max_vlan-50, start=51, sps=self.sps[1])

        self.step.genStep('2. Configure ECVB with 10 LAN and 10 WAN VLAN interfaces assigned to unique LAN and WAN labels.')
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="lan2", num=50, start=131, sps=self.sps[0])
        self.a_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.configureSubInterfaceFromAppliance(self.a_deployment, interface_name="wan2", num=self.max_vlan-50, start=181, sps=self.sps[0])

        for i in range(131,200):
            output = self.wanemsession.execute('ip route | grep "10.21.%d" | grep via' % i)
            lines = output.splitlines()
            for line in lines:
                self.wanemsession.execute('ip route del %s' % line)

        self.configureVLANOnTGWanEM(self.tgs[0]["tgsess"], num=50, start=131, interface_name="eth3", target="tg")
        self.configureVLANOnTGWanEM(self.tgs[1]["tgsess"], num=50, start=1, interface_name="eth1", target="tg")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan-50, start=51, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=self.max_vlan-50, start=181, interface_name="eth1")

        self.step.genStep("2. Create multiple BIOs to match the LAN traffic and WAN links and bonding policies.")
        self.index =  [random.randint(56, 63), random.randint(64, 71), random.randint(72, 85)]
        self.tga_network = [random.randint(131, 138), random.randint(139, 146), random.randint(147, 150)]
        self.step.genInfo("Will try with %s" % str(self.index))

        for spsession in self.spsessions:
            self.deleteAcl(spsession)
        for i in self.index:
            self.acl_name = "acl_yotan%d" % i
            self.ol_name = "ol_yotan%d" % i
            for spsession in self.spsessions:
                spsession.execute("")
                spsession.execute("access-list %s 10 permit matchstr either_ip:10.21.%d.20/32" % (self.acl_name, self.tga_network[self.index.index(i)]))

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
        for i in self.tga_network:
            #ip route add <redacted-ip>/32 via <redacted-ip> dev eth2.212
            self.step.genInfo("Run on tgb: ip route add 10.21.%d.20/32 via 10.21.%d.10 dev eth1.%d" % (i, i-130, i-130))
            self.step.genInfo("Run on tga: ip route add 10.21.%d.20/32 via 10.21.%d.10 dev eth3.%d" % (i-130, i, i))

            self.tgs[1]["tgsess"].execute("ip route add 10.21.%d.20/32 via 10.21.%d.10 dev eth1.%d" % (i, i-130, i-130))
            self.tgs[0]["tgsess"].execute("ip route add 10.21.%d.20/32 via 10.21.%d.10 dev eth3.%d" % (i-130, i, i))

        for i in self.tga_network:
            self.tgs[1]["tgsess"].execute("nohup ping 10.21.%d.20 -I eth1.%d&" % (i, i-130))

        for i in self.tga_network:
            self.checkTraffic(i, self.index[self.tga_network.index(i)])

        self.step.genInfo("Running traffic for 30 seconds.")
        time.sleep(30)

        self.step.genInfo("Check flow details again.")
        for i in self.tga_network:
            self.checkTraffic(i, self.index[self.tga_network.index(i)])

    def checkTraffic(self, index, ol_number):
        self.step.genInfo("Verify flow with 10.21.%d.20 and 10.21.%d.20" % ((index-130), (index)))
        find = False
        check_value = "ol_yotan%d" % ol_number
        for i in range(10):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=["10.21.%d.20" % (index-130), "10.21.%d.20" % (index)])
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
        # self.tgs[1]["tgsess"].execute("killall -9 ping")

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
        self.tg_names = ["autovls-tga", "autovls-tgb"]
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
        time.sleep(20)
        self.addInterfaceLabels()
        self.wanemsession = createWanemCliSession()
        self.lan_labels = self.gmsrest.getLANLabels()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.vlan = 0
        self.bonding_policy = "1"
        self.ol_name = "ol_yotan"

        self.orig_version = getApplianceVersion(self.spsessions[0], 'full')

    def configureVLANOnTGWanEM(self, session, num=50, start=131, interface_name="eth1", target="wanem"):
        self.removeAllVlansOnInterface(session, interface_name=interface_name)
        for i in range(start, start+num):
            if target == "wanem":
                ip = 1
            else:
                ip = 20
            session.execute("ip link add link %s name %s.%d type vlan id %d" % (interface_name, interface_name, i, i))
            session.execute(("ifconfig %s.%d 10.21.%d.%d netmask 255.255.255.0") % (interface_name, i, i, ip))

    def reboot(self):
        self.spsessions[0].execute("wr m")
        self.spsessions[0].execute("reboot noconfirm")
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.step.genStep("Wait 30 seconds to reboot spa" )
        time.sleep(30)
        self.step.genStep("Regain appliance session")
        self.spsessions[0].close()
        self.spsessions[0] = ApplianceSession(self.sps[0])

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

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100, start=131, sps=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                j = 50
                k = 0
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)

                    label = ""
                    if interface_name.startswith("wan"):
                        label = self.wan_labels["MPLS" + str(j)]
                        vlan_next = "10.21.%d.1" % i
                        j = j + 1
                    else:
                        label = self.lan_labels["Data" + str(k)]
                        vlan_next = ""
                        k = k + 1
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
                        "label": label,
                        "maxBW": {"outbound": "4000"} if interface_name.startswith("wan") else {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        self.step.genInfo("Add vlan number: %d" % num)
        self.step.genInfo(json.dumps(json_data))
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, sps)
        return ret

    def tearDown_Case(self):
        self.tgs[1]["tgsess"].execute("killall -9 ping")
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        for i in range(200):
            not_completed = False
            #{"pendingSitesCount":3,"doneSitesCount":2,"doneTime":1557468830077}
            data = getGmsRestSession("orchestration/progress")
            for item in data:
                if item["status"] != "COMPLETED":
                    self.step.genInfo("Waiting gms syn data to appliance.")
                    not_completed = True
                    break
            if not not_completed:
                break
            else:
                time.sleep(20)
        self.gmsrest.renameInterfaceLabels()
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.removeAllVlansOnInterface(self.tgs[1]["tgsess"], interface_name="eth1")

