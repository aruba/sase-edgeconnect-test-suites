import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_source_nat_enable_nat_pat
]
class TestSourceNATEnableNatPat(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53346:Verify the routing with lan subnet sharing enabled and nat+pat configured
    author: Roxanne
    """

    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.pat = 1
        self.use_nat_pool = True

    def test_source_nat_enable_nat_pat(self):
        self.systemVxoaBranchNatTemp()

    def configSubnetSharing(self):
        configLocalSubnetsSharing(self.spsessions[0], status='enable')
        configLocalSubnetsSharing(self.spsessions[1], status='enable')
        time.sleep(10)