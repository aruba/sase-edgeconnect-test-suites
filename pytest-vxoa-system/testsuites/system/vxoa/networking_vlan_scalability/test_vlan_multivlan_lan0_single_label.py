import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.systemtest_vxoa_vlan_scalability_mini_reg,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_multivlan_lan0_single_label
]
class TestVlanMultiVlanLan0SingleLabel(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49509: Verification of data traffic over multiple VLANs configured on single LAN sub-interfaces with single LAN label
    author: ytan
    """
    def test_vlan_multivlan_lan0_single_label(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.step.genStep(('1. Create VLAN interfaces on LAN0 with VLANIDs 21,22,23,24 and 25 (with ip/mask as ' + lab_credentials.get('ip_1382') + '/24, ' + lab_credentials.get('ip_1483') + '/24...)'))
        self.lan_labels = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS + "/lan")
        self.wan_labels = self.gmsrest.getWANLabels()
        assert_true(len(self.lan_labels) == 2)
        self.labels = []
        for label_id in self.lan_labels:
            self.labels.append(label_id)

        self.step.genStep('2. Assign each of the LAN sub interfaces with a single LAN label (None or Data or Voice).')
        self.configureSubInterfaceFromAppliance(self.c_deployment, interface_name="lan0", num=2)

        self.step.genStep('2.1 Configure inline router mode on ECVA')
        self.deployment_mod = {
            "sysConfig": {"mode": "router", "bonding": True, "tenG": False, "maxBW": "4000", "maxInBW": "",
                          "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False, "inline": True,
                          "serverPerSegment": False, "license":
                              {"ecMini": False, "ecPlus": False, "ecBoost": True, "ecBoostBW": 4000, "ecTier": "",
                               "ecTierBW": 0}, "haIf": ""},
           "modeIfs": [
               {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                   {"ip": (lab_credentials.get('ip_1410')), "mask": "24", "vlan": "", "subif": "null", "wanNexthop": (lab_credentials.get('ip_1411')),
                    "wanSide": False, "lanSide": True, "dhcp": False, "intf_mode": "static", "harden": 0,
                    "behindNAT": "none", "label": "", "maxBW": {}, "zone": 0, "comment": "", "vrf": 0, "version": 4,
                    "proxy_arp": False}]},
               {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                   {"ip": (lab_credentials.get('ip_1406')), "mask": "24", "vlan": "", "subif": "null", "wanNexthop": (lab_credentials.get('ip_1408')),
                    "wanSide": True, "lanSide": False, "dhcp": False, "intf_mode": "static", "harden": 0,
                    "behindNAT": "none", "label": "1", "maxBW": {"outbound": "4000"}, "zone": 0, "comment": "",
                    "vrf": 0, "version": 4, "proxy_arp": False}]}],
           "dpRoutes": [],
           "dhcpFailover": {}
        }
        ret = appliancePostBySp(RestURL.DEPLOYMENT, self.deployment_mod, self.sps[0])
        self.step.genInfo(ret)

        output = self.tgs[0]["tgsess"].execute("ip route")
        lines = output.splitlines()
        for line in lines:
            if line.startswith((lab_credentials.get('ip_1448'))) or line.startswith((lab_credentials.get('ip_1453'))):
                self.tgs[0]["tgsess"].execute("ip route del %s" % line)

        self.tgs[1]["tgsess"].execute("ip link add link eth1 name eth1.131 type vlan id 131")
        self.tgs[1]["tgsess"].execute(("ifconfig eth1.131 " + lab_credentials.get('ip_1448') + " netmask 255.255.255.0"))
        self.tgs[1]["tgsess"].execute(("ip route add %s/32 via " + lab_credentials.get('ip_1447') + " dev eth1.131") % self.tb_para["tga-eth1"])

        self.tgs[1]["tgsess"].execute("ip link add link eth1 name eth1.132 type vlan id 132")
        self.tgs[1]["tgsess"].execute(("ifconfig eth1.132 " + lab_credentials.get('ip_1453') + " netmask 255.255.255.0"))

        output = self.tgs[1]["tgsess"].execute("ifconfig")

        self.step.genStep('3. Create a BIO with match traffic for the LAN traffic (LAN port ACL or appliance ACL or Overlay ACL) from all the sub interfaces.')
        self.createOverlay()
        """
        autovls-vr2#configure terminal
        Enter configuration commands, one per line.  End with CNTL/Z.
        autovls-vr2(config)#interface GigabitEthernet3
        autovls-vr2(config-if)#ip route <redacted-ip> 255.255.240.0 <redacted-ip>
        %Inconsistent address and mask
        autovls-vr2(config)#ip route <redacted-ip> 255.255.255.0 <redacted-ip>
        autovls-vr2(config)#ip route <redacted-ip> 255.255.255.0 <redacted-ip>
        """
        self.tgs[1]["tgsess"].execute("ping %s -c 20 -s 1000 -I eth1.131" % self.tb_para["tga-eth1"], timeout=30)
        time.sleep(2)
        for i in range(10):
            output = self.tgs[1]["tgsess"].execute("ping %s -c 5 -s 1000 -I eth1.131" % self.tb_para["tga-eth1"], timeout=30)
            self.step.genInfo(output)
            if "1008 bytes from" in output:
                break
            else:
                time.sleep(2)
        assert_true("1008 bytes from" in output)
        self.tgs[1]["tgsess"].execute(("ip route del %s/32 via " + lab_credentials.get('ip_1447') + " dev eth1.131") % self.tb_para["tga-eth1"])
        self.tgs[1]["tgsess"].execute(("ip route add %s/32 via " + lab_credentials.get('ip_1452') + " dev eth1.132") % self.tb_para["tga-eth1"])
        output = self.tgs[1]["tgsess"].execute("ping %s -c 20 -s 1000 -I eth1.132" % self.tb_para["tga-eth1"], timeout=30)
        self.step.genInfo(output)
        assert_true("1008 bytes from" in output)
        self.tgs[1]["tgsess"].execute("nohup ping %s -c 1000 -s 1000 -I eth1.132 &" % self.tb_para["tga-eth1"])
        json_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[self.tb_para["tga-eth1"], (lab_credentials.get('ip_1453'))])
        if json_data != {}:
            json_data = json_data['General']['Route']
            self.step.genInfo(json_data)
            assert_true(self.ol_name in json_data["Tx Action"])


    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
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
        self.tCli = TunnelsCli()

    def configureSubInterfaceFromAppliance(self, json_data, interface_name="lan0", num=100):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(131, 131 + num):
                    vlan_ip = "10.21.%d.12" % i
                    vlan_ip_tgb = "10.21.%d.20" % i
                    vlan_id = str(i)
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": "",
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": self.labels[i-131],
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
            if mIf['ifName'] == "wan0":
                wan_labels = self.gmsrest.getWANLabels()
                mIf["applianceIPs"][0]["label"] = wan_labels["MPLS"]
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
        time.sleep(10)
        self.gmsrest.addApplyOverlays(nepk=[self.a_ne, self.c_ne], overlayid=self.ol_id)

        self.step.genStep("Verify 2 tunnels are applied by overlay on spa.")
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

    def tearDown_Case(self):
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
        self.tgs[1]["tgsess"].execute("ip link delete eth1.131")
        self.tgs[1]["tgsess"].execute("ip link delete eth1.132")
        for spsession in self.spsessions:
            spsession.execute("no access-list %s" % self.acl_name)
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

