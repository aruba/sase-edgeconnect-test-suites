import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.FastMTUDiscovery,
    pytest.mark.test_vxoa_FastMTUDiscovery_00_setup
]
class TestFastMTUDiscoverySetup(SystemVxoaFastMTUDiscoveryTemp, FlowsHelpers, TestCase):
    """
    VXOA-63793 : FastMTUDiscovery Setup to create Labels on GMS & set labels for Wan0 & Wan1 on ECVA & ECVC
    author: Nithya Veluswamy

    Catagory/Group:SDWAN
    Feature: Fast MTU Discovery
    Supported Version: <redacted-ip>+

    1.Get WanLabels
    2.Check & Create MPLS1 & INET1 Labels on GMS
    3.Set Wan0 Label MPLS1 & Wan1 Label INET1 on both ECVA & ECVC
    """
    def init(self):
        pass

    def test_vxoa_FastMTUDiscovery_Setup(self):

        rest = GmsRest()
        self.step.genStep("############ GET WAN LABELS ###########")
        wanLables = rest.getWANLabels()

        self.step.genStep("############ Check & Create MPLS1 & INET1 Labels on GMS")
        if 'MPLS1' in wanLables:
            self.create_label(type="wan", name="MPLS1")
        elif 'INET1' in wanLables:
            self.create_label(type="wan", name='INET1', active=True, topology=0)

        self.step.genStep("############# SET LABELS MPLS1 to Wan0 & INET1 to Wan1 #############")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[2], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[2], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan2", sp=self.sps[2], lable="MPLS2", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[0], lable="MPLS1", type="wan")
        self._add_Lan_WAN_label(interface="wan1", sp=self.sps[0], lable="INET1", type="wan")
        self._add_Lan_WAN_label(interface="wan0", sp=self.sps[1], lable="MPLS2", type="wan")
