import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from collections import OrderedDict
from api.common.vrcli import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_nat_d,
    pytest.mark.datapath_nat_d,
    pytest.mark.test_enable_nat_in_edge_ha_deployment_with_port
]
class TestEnableNATInEdgeHADeploymentWithPort(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-53412: Verify NAT in HA where we translate port address for HA traffic
    author: Roxanne
    testbed: natd
    """
    def init(self):
        self.priority = 10
        self.proto = "any"
        self.interface = "lan0"
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.trans_src = ""
        self.trans_dst = self.tgs[1]['datapath_ip'] + '/32'
        self.dst_port = "6001"
        self.trans_dport = "5001"
        self.proto = "udp"
        self.nat_ip = (lab_credentials.get('ip_2907'))

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps_name = ['regnatd-ecva1', 'regnatd-ecva2', 'regnatd-ecvb1']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createSpecificTgInfos(['regnatd-tgb1', 'regnatd-tga1'], params_match_rule='full')
        self.vrs_name = ['regnatd-vr1', 'regnatd-vr2', 'regnatd-vr3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.gmsrest = GmsRest()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.flowsCli = FlowsCli()
        self.mode = "ipsec_udp"
        self.port = 12000

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('a1')][0]['id']
        self.a2_ne = [x for x in appliances if x['hostName'].endswith('a2')][0]['id']
        self.b_ne = [x for x in appliances if x['hostName'].endswith('b1')][0]['id']

        self.init()

    def test_enable_nat_in_edge_ha_deployment_without_failover_condition(self):
        self.enableNATFlagUnderDeployment()
        self.configureHA()

        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva2-wan0-ip'], None,
                                  self.tb_para['ecva2-wan0-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False)
        self.step.genStep("Configure NAT Rule on VR3")
        self.configureNATRuleOnVR(self.vrs[2]['vr_sess'], self.tb_para['ecvb1-wan1-ip'], None,
                                  self.tb_para['ecvb1-wan1-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[2]
        self.verifyTunnelChanges(self.spsessions[0], self.tunnel_mpls, self.tb_para['ecvb1-wan0-nat-ip'])

        self.configSubnetSharing()

        self.addStaticRoute()
        self.configNATRule()
        self.checkRuleCreatedByTunbug(self.spsessions[0])

        self.sendTraffic()
        self.checkNatTranslationByTunbug(self.spsessions[0])
        self.verifyFlow(self.sps[0])

    def addStaticRoute(self):
        self.step.genStep("Add a static route without next hop and interface and advertise it to Ecorg Peers")
        self.spsessions[0].execute("subnet %s" % self.dst_subnet)
        time.sleep(10)

    def configSubnetSharing(self):
        for i in range(3):
            configLocalSubnetsSharing(self.spsessions[i], status='enable')
        time.sleep(10)

    def enableNATFlagUnderDeployment(self):
        self.step.genStep("Under deployment page enable NAT flag for wan0 interface on appliances")
        old_rest1 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.old_rest1 = copy.deepcopy(old_rest1)
        old_rest1['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest1['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest1, self.sps[0])

        old_rest2 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.old_rest2 = copy.deepcopy(old_rest2)
        old_rest2['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest2['modeIfs'][1]['applianceIPs'][0]['label'] = "2"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

        old_rest3 = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.old_rest3 = copy.deepcopy(old_rest3)
        old_rest3['modeIfs'][1]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest3['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        old_rest3['modeIfs'][2]['applianceIPs'][0]['behindNAT'] = "auto"
        old_rest3['modeIfs'][2]['applianceIPs'][0]['label'] = "2"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest3, self.sps[2])

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': ['2']})
        self.tCli.verifyTunnelsUpCount(self.spsessions[0], max_tun=2, loops=40, interval=20)

    def applyOverlay(self, bonding_policy, wan_ports={'primary': ['1', '2'], 'backup': []}):
        self.step.genStep("Delete all tunnels.")
        deleteTunnel(self.spsessions)
        self.step.genStep('Configure IPSec UDP Tunnel between appliances')
        bp = {'ha': '1', 'hq': '2', 'ht': '3', 'he': '4'}
        self.step.genStep("Add and apply overlay: bonding policy %s, wan ports: %s." % (bonding_policy, wan_ports))
        ol = {'name': "ipsec_udp_test",
              'bondingPolicy': bp[bonding_policy],
              'wanPorts': wan_ports,
              'match': {
                  "overlayAcl": "{\"data\":{\"Overlay_ipsec_udp_test\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        ol_id = self.gmsrest.addOverlay(ol)

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecva2', 'regnatd-ecvb1']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)

        time.sleep(90)

    def configNATRule(self):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads(
            '{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "%s", "proto": "%s", "src_subnet": "%s","dst_subnet": "%s", "dst_port": "%s"},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": "%s"}}}}}'
            % (
            self.priority, self.direction, self.interface, self.proto, self.src_subnet, self.dst_subnet, self.dst_port,
            self.trans_src, self.trans_dst, self.trans_dport),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, self.sps[0])

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.priority), self.sps[0])

    def checkRuleCreatedByTunbug(self, sess):
        response = sess.execute("tunbug nf9")
        assert_true(self.direction in response)
        assert_true(self.src_subnet.split("/")[0] in response)
        assert_true(self.dst_subnet.split("/")[0] in response)

    def checkNatTranslationByTunbug(self, sess):
        sess.execute("tunbug 722")
        response = sess.execute("tunbug 723")
        ret = re.findall(r'LAN NAT  :(.*)', response)[0]
        actual_nat_ip = re.findall(r'\(NAT-IP:NAT-Port\)(\S+):', ret)[0]
        assert_true(self.direction in ret)
        assert_true(self.nat_type in ret)
        assert_true(actual_nat_ip in self.nat_ip)
        self.nat_ip = actual_nat_ip

    def verifyFlow(self, sp):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tgs[0]['datapath_ip'], self.nat_ip, self.dst_port, sp)
        details = details_all['NAT'][self.tab]
        self.step.genInfo(
            "Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.tgs[1]['datapath_ip']))
        assert_equal(details['Original IP'], self.tgs[1]['datapath_ip'])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo(
            "Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

        self.step.genInfo(
            "Verify Original Port: Actual: %s, Expected: %s." % (details['Original Port'], self.trans_dport))
        assert_equal(details['Original Port'], self.trans_dport)

        self.step.genInfo("Verify  NAT Port: Actual: %s, Expected: %s." % (details['NAT Port'], self.dst_port))
        assert_equal(details['NAT Port'], self.dst_port)

    def restore(self):
        self.deleteNatRules()
        self.removeHA()
        self.restoreStaticRoute()

    def restoreDeployment(self):
        self.step.genStep("Restore Deployment")
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest1, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest2, self.sps[1])
        appliancePostBySp(RestURL.DEPLOYMENT, self.old_rest3, self.sps[2])

    def configureHA(self):
        self.step.genStep('Configure HA on appliance A1 and A2')
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a2_ne,
                           {"overlaySettings": {"ipsecUdpPort": "10004", "isUserDefinedIPSecUDPPort": True}})

        a_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne)
        a2_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne)

        a_deployment['sysConfig']['haIf'] = "lan1"
        a2_deployment['sysConfig']['haIf'] = 'lan1'

        a_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2869')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2870')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 100}], "side": "wan"})

        a_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2872')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none",
             "maxBW": {}, "haif": True, "zone": 0, "vlan": 102}], "side": "lan"})

        a2_deployment['modeIfs'].append({"devNum": "rtr4", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2870')), "mask": 30, "wanNexthop": "", "dhcp": False, "lanSide": True,
             "wanSide": False, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {},
             "haif": True, "zone": 0, "vlan": 100}], "side": "lan"})
        a2_deployment['modeIfs'].append({"devNum": "rtr5", "ifName": "lan1", "applianceIPs": [
            {"ip": (lab_credentials.get('ip_2871')), "mask": 30, "wanNexthop": (lab_credentials.get('ip_2872')), "dhcp": False, "lanSide": False,
             "wanSide": True, "label": "", "harden": 0, "behindNAT": "none", "maxBW": {"outbound": "4000"},
             "haif": True, "zone": 0, "vlan": 102}], "side": "wan"})

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne, a2_deployment)

        postGmsRestSession(GmsRestURL.HAGROUPS,
                           {"0": {"appliances": [{"nePk": self.a_ne, "haIf": "lan1"},
                                                 {"nePk": self.a2_ne, "haIf": "lan1"}],
                                  "subnet": (lab_credentials.get('ip_2868') + "/24"), "mask": 30, "vlanStart": 100}})

        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)

    def removeHA(self):
        a_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}},
            "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1540')), "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {},
                     "zone": 0, "comment": ""}]},
                {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1537')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1539')), "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1550')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1552')), "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]}], "dpRoutes": []
        }

        a2_deployment = {
            "sysConfig": {"mode": "router", "bonding": False, "tenG": False, "maxBW": "4000", "maxInBWEnabled": False,
                          "maxInBW": "4000", "useMgmt0": False, "propagateLinkDown": False, "singleBridge": False,
                          "inline": True,
                          "license": {"ecMini": False, "ecPlus": False, "ecBoost": False, "ecBoostBW": 0, "ecTier": "",
                                      "ecTierBW": 0}},
            "modeIfs": [
                {"devNum": "rtr1", "ifName": "lan0", "ifSide": "lan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1541')), "mask": "24", "subif": None, "wanNexthop": "", "wanSide": False,
                     "lanSide": True, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "", "maxBW": {},
                     "zone": 0, "comment": ""}]},
                {"devNum": "rtr2", "ifName": "wan0", "ifSide": "wan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1538')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1539')), "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]},
                {"devNum": "rtr3", "ifName": "wan1", "ifSide": "wan", "applianceIPs": [
                    {"ip": (lab_credentials.get('ip_1551')), "mask": "24", "subif": None, "wanNexthop": (lab_credentials.get('ip_1552')), "wanSide": True,
                     "lanSide": False, "dhcp": False, "harden": 0, "behindNAT": "none", "label": "",
                     "maxBW": {"outbound": "4000"}, "zone": 0, "comment": ""}]}], "dpRoutes": []
        }

        self.step.genStep('Unconfigure HA')

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a_ne, a_deployment)
        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % self.a2_ne, a2_deployment)
        postGmsRestSession(GmsRestURL.HAGROUPS, {})

        time.sleep(20)

    def restorePort(self):
        self.default_port = "12000"
        self.step.genStep("Restore ipsec udp port to %s" % self.default_port)
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.a2_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})
        postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % self.b_ne,
                           {"overlaySettings": {"ipsecUdpPort": self.default_port, "isUserDefinedIPSecUDPPort": True}})

    def restoreStaticRoute(self):
        self.step.genStep("Restore static route")
        self.spsessions[0].execute("no subnet %s" % self.dst_subnet)

    def sendTraffic(self):
        self.tgs[1]['tgsess'].execute('nohup iperf -s -p %s -u &' % self.trans_dport)
        self.tgs[0]['tgsess'].execute('nohup iperf -c %s -t 1000 -b 10.000000M -p %s -u &' % (self.nat_ip, self.dst_port))
        self.step.genStep("Send traffic already")
        time.sleep(3)

    def abortTraffic(self):
        self.step.genStep("Abort traffic.")
        self.tgs[0]['tgsess'].execute('pkill -9 iperf')
        self.tgs[1]['tgsess'].execute('pkill -9 iperf')