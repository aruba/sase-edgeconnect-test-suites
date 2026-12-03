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
    pytest.mark.test_enable_nat_with_vrrp_configured_on_lan_side_verify_nat_works
]
class TestEnableNATWithVRRPConfiguredOnLanSideVerifyNATWorks(SystemVxoaNatDTemp, TestCase):
    """
    VXOA-53389: Enable NAT with VRRP configured on LAN side and verify NAT works
    author: Roxanne
    testbed: natd
    """
    def init(self):
        self.priority = 10
        self.tab = "LAN SNAT"
        self.nat_type = "source-nat"
        self.direction = "outbound"
        self.proto = "any"
        self.interface = "lan0"
        self.dst_port = ""
        self.trans_dport = ""
        self.src_subnet = self.tgs[0]['datapath_ip']+'/32'
        self.dst_subnet = self.tgs[1]['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""
        self.nat_ip = (lab_credentials.get('ip_2396'))

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.sps_name = ['regnatd-ecva1', 'regnatd-ecvb1']
        self.sps = [ApMgmGlobals.getApplianceByIndex(x) for x in self.sps_name]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.tgs = createSpecificTgInfos(['regnatd-tga1', 'regnatd-tgb1'], params_match_rule='full')
        self.vrs_name = ['regnatd-vr1', 'regnatd-vr2', 'regnatd-vr3']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        self.gmsrest = GmsRest()
        self.wan_labels = self.gmsrest.getWANLabels()
        self.tCli = TunnelsCli()
        self.flowsCli = FlowsCli()
        self.mode = "ipsec_udp"
        self.port = 12000
        self.tunnel_mpls = "to_%s_MPLS1-MPLS1" % self.sps_name[1]
        self.init()

    def test_enable_nat_with_vrrp_configured_on_lan_side_verify_nat_works(self):
        self.enableNATFlagUnderDeployment()
        self.step.genStep("Configure NAT Rule on VR1")
        self.configureNATRuleOnVR(self.vrs[0]['vr_sess'], self.tb_para['ecva1-wan0-ip'], None,
                                  self.tb_para['ecva1-wan0-nat-ip'], change=False)

        self.step.genStep("Configure NAT Rule on VR2")
        self.configureNATRuleOnVR(self.vrs[1]['vr_sess'], self.tb_para['ecvb1-wan0-ip'], None,
                                  self.tb_para['ecvb1-wan0-nat-ip'], change=False)

        self.createIPSecUDPTunnels()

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
        self.spsessions[0].execute("subnet %s" % self.trans_src)
        time.sleep(10)

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='disable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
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
        old_rest2['modeIfs'][1]['applianceIPs'][0]['label'] = "1"
        appliancePostBySp(RestURL.DEPLOYMENT, old_rest2, self.sps[1])

    def createIPSecUDPTunnels(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.startOverlayManager()
        self.applyOverlay('ha', {'primary': ['1'], 'backup': []})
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
        nepks_selected = [x['nePk'] for x in [x for x in appliances if x['hostName'] in ['regnatd-ecva1', 'regnatd-ecvb1']]]
        self.gmsrest.addApplyOverlays(nepk=nepks_selected, overlayid=ol_id)

        time.sleep(90)

    def configNATRule(self):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads(
            '{"map1": {"prio": {"%s": {"dir": "%s", "enable": true, "comment": "", "gms_marked": false,"match": {"intf": "%s", "proto": "%s", "src_subnet": "%s","dst_subnet": "%s", "dst_port": "%s"},"set": {"trans_src": "%s", "trans_dst": "%s", "trans_dport": "%s"}}}}}'
            % (self.priority, self.direction,self.interface, self.proto, self.src_subnet,self.dst_subnet, self.dst_port, self.trans_src, self.trans_dst, self.trans_dport),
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
        details_all = self.getFlowDetailRest(self.nat_ip, self.tgs[1]['datapath_ip'], '0', sp)
        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        assert_equal(details['Original IP'], self.src_subnet.split("/")[0])

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

        self.step.genInfo("Verify  Priority: Actual: %s, Expected: %s." % (details['Priority'], self.priority))
        assert_equal(int(details['Priority']), self.priority)

    def restore(self):
        self.deleteNatRules()

    def restorePort(self):
        pass
