import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_nat_works_with_interface_hardening_firewall_setting
]
class TestVerifyNATWorksWithInterfaceHardeningFirewallSetting(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53378: Verify that NAT works with interface hardening setting
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_nat_works_with_interface_hardening_firewall_setting(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.configureFirewallSetting(self.security_modes[1])

    def after(self):
        self.configureFirewallSetting(self.security_modes[0])

    def createTunnels(self):
        spb_wan0 = self.tb_para['ecvb-wan0-ip']
        spa_wan0 = self.tb_para['ecva-wan0-ip']
        self.tunnel_names = ["b2a", "a2b"]
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)
        self.step.genStep('Use CLI to create a new tunnel between appliances.')
        for i, sess in enumerate(self.spsessions):
            local_ip = spb_wan0 if i == 0 else spa_wan0
            remote_ip = spa_wan0 if i == 0 else spb_wan0
            sess.execute("interface tunnel %s create %s %s 32 auto gre" % (self.tunnel_names[i], local_ip, remote_ip))
            sess.execute("interface tunnel %s ipsec enable" % self.tunnel_names[i])
            sess.execute("interface tunnel %s admin up" % self.tunnel_names[i])