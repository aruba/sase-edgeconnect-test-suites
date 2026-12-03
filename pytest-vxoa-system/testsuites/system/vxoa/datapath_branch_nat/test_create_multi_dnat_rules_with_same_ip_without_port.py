import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from collections import OrderedDict

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_multi_dnat_rules_with_same_ip_without_port
]
class TestCreateMultiDnatRulesWithSameIPWithoutPort(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53353: Create multiple d-nat rules with same ip address without port and verify that it works
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip']+'/32'
        self.prioritys = [10, 20, 30]

    def configNATPool(self, sp):
        pass

    def test_create_multi_dnat_rules_with_same_ip_without_port(self):
        self.systemVxoaBranchNatTemp()

    def configNATRule(self, sp):
        self.step.genStep('Configure nat rule on appliance.')
        data = json.loads(('{"map1":{"prio":{"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"0.0.0.0/0","dst_subnet":"%s"},"set":{"trans_dst":"%s"}},"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"0.0.0.0/0","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"","trans_dst":"%s","trans_dport":""}},"%s":{"dir":"inbound","enable":true,"comment":"","gms_marked":false,"match":{"intf":"any","proto":"any","src_subnet":"0.0.0.0/0","dst_subnet":"%s","dst_port":""},"set":{"trans_src":"","trans_dst":"%s","trans_dport":""}}}}}')
                          % (int(self.prioritys[0]), self.dst_subnet, self.trans_dst, int(self.prioritys[1]), self.dst_subnet, self.trans_dst, int(self.prioritys[2]), self.dst_subnet,  self.trans_dst),
            object_pairs_hook=OrderedDict)
        appliancePostBySp(RestURL.BRANCH_NAT_RULES, data, sp)

    def deleteNatRules(self):
        self.step.genStep('Delete nat rule on appliance.')
        for i in range(3):
            applianceRestDeleteBySp(RestURL.NAT_PRIORITY % ("map1", self.prioritys[i]), self.sps[0])