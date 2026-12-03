import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC14_WAN_defaultVRF
]
class TestVrfDatapathdefaultVRFwan0(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56489
    Steps:
    Set wan0 interface with default vrf on appliance A
    add label and firewall zone to interfaces and verify that wan0 interface is added with the settings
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
                "ip": self.sp1_wan_ips[0],  # spa wan0 ip
                "fwmode":"Harden"
                }]
        }

    def test_VRF_datapath_TC14_WAN_defaultVRF(self):
        self.update_deployment_profile_vrf(self.sp1, label_update=True, fwmode_update = True, interfaces=[self.wan_ifaces[0]],
                                               vrfs=self.default_list,
                                               zones=self.default_list, fwmodes=[self.params[self.wan_ifaces[0]][0]["fwmode"]],labels=self.all_wan_labels[:1]) #[wan0 label will come] will come
        self.verify_deployment_params(self.params)
