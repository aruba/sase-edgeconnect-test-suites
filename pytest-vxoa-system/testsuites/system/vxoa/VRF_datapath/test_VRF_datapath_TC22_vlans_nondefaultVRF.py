import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC22_vlans_nondefaultVRF
]
class TestVrfDatapathNondefaultVRFVLan1VLan2(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56492
    Steps:
    Set vlan1,vlan2 interface with non default vrf on appliance A
    add label and firewall zone to interfaces and verify that vlan1/vlan2 interface is added with the settings
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.params = {
            "appliance":self.sp1,
            self.appA_lan_ifaces[1]:[
                {
                "vrf": self.all_segments[0],  # Red
                "zone": self.default_list[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan1_subiface_ip[0],  # spa lan1 sub ifcae ip
                "vlan":self.lan1_vlan[0]
                }],
            self.appA_lan_ifaces[2]:[
                {
                    "vrf": self.all_segments[1],  # Green
                    "zone": self.default_list[1],
                    "label": self.all_lan_labels[1],
                    "ip": self.lan2_subiface_ip[0],  # spa lan2 sub iface ip
                    "vlan":self.lan2_vlan[0]
                }],
        }

    def test_VRF_datapath_TC22_vlans_nondefaultVRF(self):
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], vlan=self.lan1_vlan[0],update_dep=self.params[self.appA_lan_ifaces[1]][0].copy()) #without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[2], self.lan2_subiface_ip[0], vlan=self.lan2_vlan[0],update_dep=self.params[self.appA_lan_ifaces[2]][0].copy())
        self.verify_deployment_params(self.params)
    def tearDown(self):
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], self.lan1_vlan[0])
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[2], self.lan2_subiface_ip[0], self.lan2_vlan[0])