import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC16_vlan_WAN_defaultVRF
]
class TestVrfDatapathdefaultVRFVLan0Wan(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56490
    Steps:
    Set vlan0,vlan1 interface on WAN with default vrf on appliance A
    add label and firewall zone, fwmode to interfaces and verify that vlan0/vlan1 interface is added with the settings
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default"]
        self.params = {
            "appliance":self.sp1,
            self.wan_ifaces[0]:[
                {
                "vrf": self.default_list[0],
                "zone": self.default_list[0],
                "label": self.all_wan_labels[0],
                "ip": self.wan0_subiface_ip[0],  # spa wan0 sub ifcae ip
                "vlan":self.wan0_vlan[0],
                "fwmode":"AllowAll"
                }]
        }

    def test_VRF_datapath_TC16_vlan_WAN_defaultVRF(self):
        self.add_sub_interface(self.sp1,self.wan_ifaces[0], self.wan0_subiface_ip[0], vlan=self.wan0_vlan[0],update_dep=self.params[self.wan_ifaces[0]][0].copy()) #without copy zones getting updated inside update_deplyoment profile
        self.verify_deployment_params(self.params)

    def tearDown(self):
        self.del_sub_interface(self.sp1, self.wan_ifaces[0], self.wan0_subiface_ip[0], self.wan0_vlan[0])