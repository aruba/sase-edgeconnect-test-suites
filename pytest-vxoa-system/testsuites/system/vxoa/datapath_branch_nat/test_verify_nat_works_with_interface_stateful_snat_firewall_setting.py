import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_verify_nat_works_with_interface_stateful_snat_firewall_setting,
    pytest.mark.datapath_branch_nat_mini
]
class TestVerifyNATWorksWithInterfaceStatefulSnatFirewallSetting(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53377: Verify that NAT works with interface Stateful firewall + SNAT setting
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_verify_nat_works_with_interface_stateful_snat_firewall_setting(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.configureFirewallSetting(self.security_modes[3])

    def after(self):
        self.configureFirewallSetting(self.security_modes[0])