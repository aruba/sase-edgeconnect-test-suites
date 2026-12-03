import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.dhcp_relay_6_compact_reg,
    pytest.mark.test_00_dhcp_relay_setup
]
class Test00DhcpRelaySetup(SystemVxoaTemp, TestCase):
    """
    VXOA-62645: Setup for dhcp relay testcases.
    author: npadala
    """

    def setUp(self):
        self.base_init()
        self.wan_labels = self.drive_data['wan_labels']
        self.wan_intfs = self.drive_data['dep_interfaces'][0:2]

    def test_00_dhcp_relay_setup(self):
        self.step.genStep("Create MPLS and Internet labels")
        self.create_label(type="wan", name=self.wan_labels[0])
        self.create_label(type="wan", name=self.wan_labels[1])
        self.step.genStep("Apply MPLS and Internet labels")
        for sp in self.sps:
            self._add_Lan_WAN_label(interface=self.wan_intfs[0], sp=sp, lable=self.wan_labels[0], type="wan")
            self._add_Lan_WAN_label(interface=self.wan_intfs[1], sp=sp, lable=self.wan_labels[1], type="wan")
        self.step.genStep("Enable subnet sharing")
        for sess in self.allspsessions:
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')
