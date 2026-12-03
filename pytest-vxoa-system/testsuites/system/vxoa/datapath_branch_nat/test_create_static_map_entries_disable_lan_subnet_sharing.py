import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_create_static_map_entries_disable_lan_subnet_sharing,
    pytest.mark.datapath_branch_nat_mini
]
class TestCreateStaticMapEntriesDisableLanSubnetSharing(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53367: Create static route map entries and disable lan subnet sharing. Verify that NAT works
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

    def test_create_static_map_entries_disable_lan_subnet_sharing(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.addSubnet()
        configLocalSubnetsSharing(self.spsessions[1], status='disable')
        self.verifyRouteLearnt(self.subnet, enable=True)
        self.tunnel_names = ["pass-through"]

    def after(self):
        self.step.genStep("Delete static route")
        self.spsessions[1].execute("no subnet %s" % self.subnet)