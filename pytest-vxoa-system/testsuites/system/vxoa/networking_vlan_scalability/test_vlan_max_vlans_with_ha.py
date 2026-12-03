import lab_credentials
import pytest
from api.common.cli_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *
from templates.vxoa.system_vxoa_vlan_scalability_temp import SystemVxoaVLANScalabilityTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_vlan_scalability,
    pytest.mark.networking_vlan_scalability,
    pytest.mark.test_vlan_max_vlans_with_ha,
    pytest.mark.skip()
]
class TestVlanMaxVlansWithHA(SystemVxoaVLANScalabilityTemp, TestCase):
    """
    VXOA-49541: Verify the appliance stability with max VLANs configured in HA test setup with full bandwidth
    author: ytan
    """
    def test_vlan_max_vlans_with_ha(self):
        self.systemVxoaVLANScalabilityTemp()

    def systemVxoaVLANScalabilityTemp(self):
        self.a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        self.b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        self.c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)
        self.configureVLANOnTGWanEM(self.wanemsession, num=2, start=2, interface_name="eth2")
        self.configureVLANOnTGWanEM(self.wanemsession, num=2, start=4, interface_name="eth3")
        #self.configureVLANOnTGWanEM(self.wanemsession, num=10, start=131, interface_name="eth1")
        self.configVLANOnVR(self.vrs[0]['vr_sess'], num=10, start=131, interface_name="GigabitEthernet3")

        self.step.genStep(
            "1. Create 30 VLAN interfaces on LAN of ECVA and ECVC and 2 VLAN interfaces on WAN of ECVA and ECVC with unique LAN and WAN labels resp.")
        self.configureSubInterfaceFromGMS(self.b_deployment, interface_name="wan0", num=5, start=2, ne=self.b_ne)
        self.configureSubInterfaceFromGMS(self.c_deployment, interface_name="wan0", num=5, start=7, ne=self.c_ne)
        self.configureSubInterfaceFromGMS(self.a_deployment, interface_name="wan2", num=10, start=131, ne=self.a_ne)

        self.index = [random.randint(2, 3), random.randint(4, 5)]

        self.step.genInfo("Will try with %s" % str(self.index))

        self.step.genStep(
            "3. Configure BIOs with 'Overlay ACL-Appliance ACL' and WAN bonding policies matching the LAN and WAN labels.")
        for spsession in self.spsessions:
            self.deleteAcl(spsession)
            self.acl_name = "acl_yotan"
            self.ol_name = "ol_yotan"
            spsession.execute("no access-list %s" % self.acl_name)
            spsession.execute("access-list %s 10 permit matchstr any" % self.acl_name)

        overlay_data = {"name": self.ol_name, "topology": {"topologyType": 1, "hubs": [], "useRegions": False},
                        "match": {"acl": self.acl_name},
                        "brownoutThresholds": {"loss": 0, "latency": 0, "jitter": 0},
                        "wanPorts": {"primary": [str(self.index[0]), str(self.index[1])], "backup": []},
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

        self.removeAllVlansOnInterface(self.tgs[0]["tgsess"], interface_name="eth3")
        self.tgs[0]["tgsess"].execute(("ip route add " + lab_credentials.get('ip_1419') + "/24 via " + lab_credentials.get('ip_1441') + " dev eth3"))
        self.tgs[0]["tgsess"].execute(("nohup ping " + lab_credentials.get('ip_1427') + " -I eth3 &") )
        self.checkTraffic()

    def createOverlay(self, overlay_data):
        self.ol_id = self.gmsrest.addOverlay(overlay_data)
        time.sleep(10)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

    def restoreLabels(self):
        for num, sess in enumerate(self.spsessions):
            cmds = [x for x in self.sps[num]['init_script'].split('\r\n') if "label" in x]
            list(map(lambda x: sess.execute(x), cmds))
            sess.execute('write memory')

    def init(self):
        self.tg_names = ["autovls-tga", "autovls-tgb"]
        self.tgs = []
        if len(self.tg_names) > 0:
            self.tgs = createSpecificTgInfos(self.tg_names, 'full')
            self.step.genStep(
                "2. From the GMS, navigate to the ECVA deployment page and configure ECVA as the HA Pair.")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        self.a_ne = [x for x in appliances if x['hostName'].endswith('a')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b')][0]['id']
        self.c_ne = [x for x in appliances if x['hostName'].endswith('c')][0]['id']
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne, {"overlaySettings": {"ipsecUdpPort": "10003"}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.c_ne, {"overlaySettings": {"ipsecUdpPort": "10004"}})
        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        b_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne)
        c_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne)

        self.orig_deploymentjson_a = copy.deepcopy(a_deployment)
        self.orig_deploymentjson_b = copy.deepcopy(b_deployment)
        self.orig_deploymentjson_c = copy.deepcopy(c_deployment)

        self.spsessions[2].execute("no system router rtr3")
        self.spsessions[2].execute("no system router rtr4")

        b_deployment['sysConfig']['haIf'] = 'wan2'
        c_deployment['sysConfig']['haIf'] = 'wan2'

        b_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan2", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_0871')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_0872')), "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 100}], "side": "wan"})
        b_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan2", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_0874')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 101}], "side": "lan"})
        c_deployment['modeIfs'].append({"devNum": "rtr3", "ifName": "wan2", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_0873')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_0874')), "dhcp": False,
             "lanSide": False, "wanSide": True, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {"outbound": "2000", "inbound": ""}, "haif": True, "vlan": 101}], "side": "wan"})
        c_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "wan2", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_0872')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {}, "haif": True,
             "vlan": 100}], "side": "lan"})
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.b_ne, b_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.c_ne, c_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {
                                                    "0": {
                                                        "appliances": [
                                                            {
                                                                "nePk": self.b_ne,
                                                                "haIf": "wan2",
                                                                "haSyncInfo": {"haSyncInterface": "wan2.164",
                                                                               "localIP": (lab_credentials.get('ip_2866')),
                                                                               "peerIP": (lab_credentials.get('ip_2867'))}
                                                            },
                                                            {
                                                                "nePk": self.c_ne,
                                                                "haIf": "wan2",
                                                                "haSyncInfo": {"haSyncInterface": "wan2.164",
                                                                               "localIP": (lab_credentials.get('ip_2867')),
                                                                               "peerIP": (lab_credentials.get('ip_2866'))}
                                                            }
                                                        ],
                                                        "subnet": self.tb_para['ha_subnet']
                                                    }
                                                })

        time.sleep(20)
        self.step.genInfo("Modify label on deployment for HA deployment")

        self.spsessions[0].execute("no cli session paging enable")
        output = self.spsessions[1].execute("show running-config")
        interface = \
            [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan2 wan')][0].split()[2]
        self.spsessions[1].execute(("system router %s ip " + lab_credentials.get('ip_0871') + " label 2") % interface)
        self.spsessions[2].execute("no cli session paging enable")
        output = self.spsessions[2].execute("show running-config")
        interface = \
            [x for x in output.split('\r\n') if x.strip().startswith('system router rtr') and x.strip().endswith('create interface wan2 wan')][0].split()[2]
        self.spsessions[2].execute(("system router %s ip " + lab_credentials.get('ip_0873') + " label 1") % interface)

        self.step.genStep("Config Overlay Manager Settings  tunnel to ipsec_udp")
        manager_data = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        manager_data['settings']['1']['mode'] = "ipsec_udp"
        manager_data['settings']['2']['mode'] = "ipsec_udp"
        manager_data['settings']['3']['mode'] = "ipsec_udp"
        ret = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, manager_data)

        self.restoreLabels()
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
        self.vrs = createSpecificVRInfo(["autovls-vr2"])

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
        for i in range(6, 16):
            set_labels["wan"][str(i)] = {"name": "MPLS" + str(i - 6), "active": True, "topology": 0}
        postGmsRestSession(GmsRestURL.GMS_INTERFACELABELS, set_labels)
        self.gmsrest.pushLabels()

    def configureSubInterfaceFromGMS(self, json_data, interface_name="lan0", num=100, start=0, ne=None):
        for mIf in json_data['modeIfs']:
            if mIf['ifName'] == interface_name:
                for i in range(start, start + num):
                    vlan_ip = "10.21.%d.10" % i
                    vlan_id = str(i)
                    if interface_name.startswith("lan"):
                        vlan_next_ip = ""
                    else:
                        vlan_next_ip = "10.21.%d.1" % i
                    subInterface_data = {
                        "ip": vlan_ip,
                        "mask": "24",
                        "vlan": vlan_id,
                        "subif": None,
                        "wanNexthop": vlan_next_ip,
                        "wanSide": False if interface_name.startswith("lan") else True,
                        "lanSide": False if interface_name.startswith("wan") else True,
                        "dhcp": False,
                        "harden": 0,
                        "behindNAT": "none",
                        "label": str(i+4) if i < 20 else str(i-131+6),
                        "maxBW": {}
                    }
                    mIf["applianceIPs"].append(subInterface_data)
        ret = postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % ne, json_data)
        self.step.genInfo(ret)

    def checkTraffic(self):
        self.step.genInfo(("Verify flow with " + lab_credentials.get('ip_1427') + " and " + lab_credentials.get('ip_1442')))
        for i in range(20):
            flow_data = self.getFlowDetailRestByIPs(col=17, val='0', ips=[(lab_credentials.get('ip_1427')), (lab_credentials.get('ip_1442'))])
            if len(flow_data) > 0:
                json_data = flow_data['General']['Route']
                self.step.genInfo(json_data)
                if "Rx Action" in list(json_data.keys()) and self.ol_name in json_data["Rx Action"]:
                    break
            else:
                time.sleep(10)
        assert_true(i < 9, "ol_yotan is not in TX Action")

    def tearDown_Case(self):
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        time.sleep(20)
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_a, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_b, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.orig_deploymentjson_c, self.sps[2])
        for i in range(200):
            not_completed = False
            # {"pendingSitesCount":3,"doneSitesCount":2,"doneTime":1557468830077}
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
        postGmsRestSession(GmsRestURL.HAGROUPS, {})
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth2")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth3")
        self.removeAllVlansOnInterface(self.wanemsession, interface_name="eth1")
        self.UnconfigVLANOnVR(self.vrs[0]['vr_sess'], num=10, start=131, interface_name="GigabitEthernet3")
        self.tgs[0]["tgsess"].execute(("ip route del " + lab_credentials.get('ip_1419') + "/24 via " + lab_credentials.get('ip_1441') + " dev eth3"))
        self.tgs[0]["tgsess"].execute("killall ping")
