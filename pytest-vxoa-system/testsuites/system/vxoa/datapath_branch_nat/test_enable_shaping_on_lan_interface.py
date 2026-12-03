import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_shaping_on_lan_interface
]
class TestEnableShapingOnLanInterface(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53396:Enable shaping on lan interface and see interaction with NAT
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_enable_shaping_on_lan_interface(self):
        self.systemVxoaBranchNatTemp()

    def enableShaping(self, status=True):
        enable = "enable" if status else "disable"
        self.step.genStep("%s Shaping on lan interface" % enable)
        self.spsessions[0].execute("shaper outbound lan0 %s" % enable)

    def configureProtocals(self):
        self.enableShaping()

    def after(self):
        self.enableShaping(status=False)

