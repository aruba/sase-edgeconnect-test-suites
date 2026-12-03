import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_different_subnets
]
class TestSourceNATDifferentSubnets(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53349: Create source nat for /30, /28 Subnets and verify that the addresses are natted correctly
    author: Roxanne
    """
    def init(self):
        self.subnet = '/30'
        self.src_subnet = self.tgb['datapath_ip'] + self.subnet
        self.dst_subnet = self.tga['datapath_ip'] + self.subnet
        self.trans_src = (lab_credentials.get('ip_2393')) + self.subnet
        self.trans_dst = ""
        self.nat_ip = (lab_credentials.get('ip_2393'))

    def configNATPool(self, sp):
        pass

    def test_source_nat_different_subnets(self):
        self.systemVxoaBranchNatTemp()
        self.abortTraffic()
        self.step.genStep("Reset all active flows")
        self.spsessions[0].execute('active-flows reset-all')
        self.step.genStep("Sleep 15 seconds")
        time.sleep(15)
        self.restoreStaticRoute()
        self.deleteNatRules()
        self.subnet = '/28'
        # only 16(0001,0000) can cover 20(0001,0100)
        self.src_subnet = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '16' + self.subnet
        self.dst_subnet = re.findall(r'.*\.', self.tga['datapath_ip'])[0] + '16' + self.subnet
        self.trans_src = (lab_credentials.get('ip_2397')) + self.subnet
        self.nat_ip = (lab_credentials.get('ip_2398'))
        self.systemVxoaBranchNatTemp()