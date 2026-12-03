import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_many_to_one_using_nat_pool
]
class TestSourceNATManyToOneUsingNatPool(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50260:Create source nat for many: 1 map using nat pool and verify that the source ip address is getting natted
    author: Roxanne
    positive case
    """

    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '0' + '/24'
        self.dst_subnet = re.findall(r'.*\.', self.tga['datapath_ip'])[0] + '0' + '/24'
        self.trans_src = self.pool_name
        self.use_nat_pool = True

    def test_source_nat_many_to_one_using_nat_pool(self):
        self.systemVxoaBranchNatTemp()
