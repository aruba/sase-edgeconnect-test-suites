import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_max_entries_ip_pool
]
class TestMaxEntriesIpPool(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53406:Test the max entries that can be added to IP pool
    author: Roxanne

    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        self.use_nat_pool = True

    def configNATPool(self, sp):
        self.step.genStep('Configure Nat pool on appliances.')
        self.pool_id = 0
        # Maximum number of pools is 200
        for i in range(200):
            pool_id = i
            pool_name_num = str(1+i)
            pool_name = "pool" + pool_name_num
            subnet_num = str(13+i)
            pool_subnet = "13.13.13.%s/32" % subnet_num
            natPool = {
                "name": pool_name,
                "dir": self.direction,
                "comment": "",
                "pat": self.pat,
                "subnet": pool_subnet
            }
            appliancePostBySp(RestURL.NAT_POOL % pool_id, natPool, sp)

    def deleteNatPools(self):
        if self.pool_name != "":
            self.step.genStep('Delete nat pools on appliance.')
            for i in range(200):
                applianceRestDeleteBySp(RestURL.NAT_POOL % i, self.sps[0])

    def test_max_entries_ip_pool(self):
        self.systemVxoaBranchNatTemp()

