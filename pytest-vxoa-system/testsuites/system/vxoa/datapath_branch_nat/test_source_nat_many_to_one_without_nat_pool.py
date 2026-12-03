import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_many_to_one_without_nat_pool,
    pytest.mark.skip()
]
class TestSourceNATManyToOneWithoutNatPool(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-xxx:Create source nat for many:1 map without nat pool and verify that the source ip address is getting natted
    author: Roxanne
    negative case
    bug: VXOA-52451: Create source nat for many:1 map, translated source ip in flow is not the one configured in nat rules
    Bowen: If we need many to 1, we have to use IP pool and such configuration should be rejected by UI.
    In UI, reject this action. So disable this case.
    """
    def init(self):
        self.src_subnet = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '0' + '/24'
        self.dst_subnet = re.findall(r'.*\.', self.tga['datapath_ip'])[0] + '0' + '/24'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_source_nat_many_to_one_without_nat_pool(self):
        self.systemVxoaBranchNatTemp()
