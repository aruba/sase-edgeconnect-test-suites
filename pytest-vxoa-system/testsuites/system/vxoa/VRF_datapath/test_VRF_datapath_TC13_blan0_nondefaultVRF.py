import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC13_blan0_nondefaultVRF
]
class TestVrfDatapathNondefaultVRFblan0(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56475
    Steps:
    Add inetrface blan0
    Set blan0 interface with non default vrf on appliance A
    add label and firewall zone to interfaces and verify that lan0/lan1 interface is added with the settings
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.params = {
            "appliance":self.sp1,
            "blan0":[
                {
                "vrf":self.all_segments[0], #Red
                "zone": self.default_list[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_subiface_ip[0]
            }]
        }
    def test_VRF_datapath_TC13_blan0_nondefaultVRF(self):
        self.add_interface("blan0", self.lan0_subiface_ip[0], self.rtr_id, spa=self.sp1,update_dep=self.params["blan0"][0].copy())
        self.verify_deployment_params(self.params)
    def tearDown(self):
        self.del_interface(self.sp1, "blan0")