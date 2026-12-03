import lab_credentials
import pytest
# coding=utf-8
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_route_entry_from_lan_nat,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateRouteEntryFromLanTag(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53368: Create a route entry with 'from lan' tag and verify that NAT works
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        # self.trans_src = "<redacted-ip>/32"
        self.trans_src = (lab_credentials.get('ip_2907') + "/32")
        self.trans_dst = ""
        self.nat_ip = (lab_credentials.get('ip_2907'))
        self.subnet = (lab_credentials.get('ip_0038') + "/24")

    def configNATPool(self, sp):
        pass

    def test_create_route_entry_from_lan_nat(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.addSubnet()
        time.sleep(20)
        self.verifyRouteLearnt(self.subnet, enable=True)

    def addSubnet(self):
        self.step.genStep("Add static route")
        self.spsessions[1].execute(("subnet %s nexthop " + lab_credentials.get('ip_1596') + " dir from-lan") % self.subnet)
        self.spsessions[1].execute(("subnet %s nexthop " + lab_credentials.get('ip_1596') + " metric 50") % self.subnet)
        time.sleep(25)

    def after(self):
        self.step.genStep("Delete static route")
        self.spsessions[1].execute("no subnet %s" % self.subnet)