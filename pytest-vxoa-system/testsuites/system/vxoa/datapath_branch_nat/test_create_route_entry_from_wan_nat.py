import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_route_entry_from_wan_nat,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateRouteEntryFromWanTag(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53369: Create a route entry with 'from wan' tag and verify that NAT works
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

        self.subnet = (lab_credentials.get('ip_0038') + "/24")

    def configNATPool(self, sp):
        pass

    def test_create_route_entry_from_wan_nat(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.addSubnet()
        self.verifyRouteLearnt(self.subnet, enable=True)

    def addSubnet(self):
        self.step.genStep("Add static route")
        self.spsessions[1].execute("subnet %s nexthop %s dir from-wan" % (self.subnet, self.tga['datapath_ip']))
        self.spsessions[1].execute("subnet %s nexthop %s metric 50" % (self.subnet, self.tga['datapath_ip']))
        time.sleep(15)

    def after(self):
        self.step.genStep("Delete static route")
        self.spsessions[1].execute("no subnet %s" % self.subnet)