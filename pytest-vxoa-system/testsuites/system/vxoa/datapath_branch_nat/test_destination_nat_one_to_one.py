import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_dest_nat_one_to_one
]
class TestDestinationNATOneToOne(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-50264:Configure inbound nat for a single IP (1:1) address and verify that dnat is working
    author: Roxanne
    """
    def init(self):
        self.tab = "LAN DNAT"
        self.nat_type = "dest-nat"
        self.direction = "inbound"
        # choose "any" in UI
        self.src_subnet = ("0.0.0.0/0")
        #self.dst_subnet = "<redacted-ip>/32"
        self.dst_subnet = (lab_credentials.get('ip_2907') + "/32")
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.trans_src = ""
        self.trans_dst = self.tgb['datapath_ip']+'/32'

    def configNATPool(self, sp):
        pass

    def test_dest_nat_one_to_one(self):
        self.systemVxoaBranchNatTemp()
