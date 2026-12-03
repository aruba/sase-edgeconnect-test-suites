import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_max_rules_nat_config
]
class TestMaxRulesNatConfig(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53407:Test max rules that can be added to NAT config
    author: Roxanne

    """
    def init(self):
        self.pool_name = "pool1"
        self.pool_subnet = (lab_credentials.get('ip_2396') + "/32")
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = self.pool_name
        # Maximum number of BNAT rules is 200
        self.max_num = 200
        self.use_nat_pool = True

    def test_max_rules_nat_config(self):
        self.systemVxoaBranchNatTemp()

    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        priority = 10
        self.pool_id = 0
        for i in range(self.max_num):
            data = json.loads('{"match": {"intf": "%s", "proto": "%s", "src_subnet": "%s","dst_subnet": "%s", "dst_port": ""},"dir": "%s","comment": "","gms_marked": false, "set": { "trans_src": "%s","trans_dst": "","trans_dport": ""}}'
                              % (self.interface, self.proto, self.src_subnet, self.dst_subnet, self.direction, self.pool_id), object_pairs_hook=OrderedDict)
            appliancePostBySp(RestURL.NAT_PRIORITY % ("map1", priority), data, sp)
            priority = priority + 10


    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        priority = 10
        for i in range(self.max_num):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", priority), self.sps[0])
            priority = priority + 10
