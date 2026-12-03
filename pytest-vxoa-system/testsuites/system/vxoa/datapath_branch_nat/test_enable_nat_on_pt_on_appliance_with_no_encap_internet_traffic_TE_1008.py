import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_on_pt_on_appliance_with_no_encap_internet_traffic_TE_1008
]
class test_enable_nat_on_pt_on_appliance_with_no_encap_internet_traffic_TE_1008(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-:
    TE-1008: SNAT on pass-through tunnels not working (This Test Case verifies VXOA-63837)

    Enable nat on passthrough tunnel on appliance with no-encap; Add a route-map entry to send traffic to the pass-through tunnel;
    At the TGB, ping <redacted-ip>; Validate Flow details showed WAN SNAT;
    author: Natasha

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.tab = "WAN SNAT"
        self.nat_ip = self.tb_para['ecvb-wan0-ip']


    def configNATPool(self, sp):
        pass

    def test_enable_nat_on_pt_on_appliance_with_no_encap_internet_traffic_TE_1008(self):
        self.systemVxoaBranchNatTemp()

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        deleteTunnel(self.spsessions)
        self.step.genStep('Enable nat on passthrough tunnel on appliance with no-encap.')
        self.tunnel_names = ['pt', 'pt']
        for i in range(2):
            local_ip = spb_wan0 if i == 0 else spa_wan0
            remote_ip = spa_wan0 if i == 0 else spb_wan0
            self.spsessions[i].execute(
            'interface tunnel pt create %s %s 100 auto no_encap' % (local_ip, remote_ip))
            self.spsessions[i].execute("interface tunnel pt admin up")
            self.spsessions[i].execute('interface tunnel pt nat-mode snat')

    def configureProtocals(self):
        self.step.genStep('Configure Route policy on appliance.')
        for i in range(2):
            deleteRoutePolicies(self.spsessions[i])
            self.spsessions[i].execute('route-map map1 10 match matchstr any')
            self.spsessions[i].execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnel_names[i])
        time.sleep(3)

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)

    def after(self):
        list(map(lambda x: deleteRoutePolicies(x), self.spsessions))

    def configNATPool(self, sp):
        pass

    def configNATRule(self, sp):
        pass

    def checkRuleCreatedByTunbug(self, sess):
        pass

    def checkNatTranslationByTunbug(self):
        pass

    def sendTraffic(self):
        self.abortTraffic()
        self.step.genInfo(self.tgb['tgsess'].execute('nohup ping %s &' % (lab_credentials.get('ip_0013'))))


    def verifyFlow(self):
        self.step.genStep("Verify NAT info")
        details_all = self.getFlowDetailRest(self.tgb['datapath_ip'],(lab_credentials.get('ip_0013')),'0', self.sps[0])

        details = details_all['NAT'][self.tab]
        self.step.genInfo("Verify  Original IP: Actual: %s, Expected: %s." % (details['Original IP'], self.src_subnet.split("/")[0]))
        if self.src_subnet.split("/")[1] == 32:
            assert_equal(details['Original IP'], self.src_subnet.split("/")[0])
        else:
            assert_true(ipaddress.ip_address(str(details['Original IP'])) in ipaddress.ip_network(
            str(self.src_subnet)))

        self.step.genInfo("Verify  NAT type: Actual: %s, Expected: %s." % (details['NAT type'], self.nat_type))
        assert_equal(details['NAT type'], self.nat_type)

        self.step.genInfo("Verify  NAT direction: Actual: %s, Expected: %s." % (details['NAT direction'], self.direction))
        assert_equal(details['NAT direction'], self.direction)

        self.step.genInfo("Verify  NAT IP: Actual: %s, Expected: %s." % (details['NAT IP'], self.nat_ip))
        assert_equal(details['NAT IP'], self.nat_ip)

