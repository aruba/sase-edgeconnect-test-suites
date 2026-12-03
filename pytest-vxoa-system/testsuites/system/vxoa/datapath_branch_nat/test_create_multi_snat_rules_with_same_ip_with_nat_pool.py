import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_multi_snat_rules_with_same_ip_with_nat_pool
]
class TestCreateMultiSnatRulesWithSameIPWithNatPool(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53344: Create multiple s-nat rules with same ip address with nat pool and verify that it works
    author: Roxanne
    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = self.pool_name
        self.prioritys = [10, 20, 30]

    def test_create_multi_snat_rules_with_same_ip_with_nat_pool(self):
        self.systemVxoaBranchNatTemp()

    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads('{"map1":{"prio":{"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"0","trans_dst":"","trans_dport":""}},"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"0","trans_dst":"","trans_dport":""}},"%s":{"dir":"outbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"%s","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"0","trans_dst":"","trans_dport":""}}}}}'
                          % (int(self.prioritys[0]),self.src_subnet, self.dst_subnet, int(self.prioritys[1]), self.src_subnet, self.dst_subnet, int(self.prioritys[2]), self.src_subnet, self.dst_subnet),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        for i in range(3):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.prioritys[i]), self.sps[0])


