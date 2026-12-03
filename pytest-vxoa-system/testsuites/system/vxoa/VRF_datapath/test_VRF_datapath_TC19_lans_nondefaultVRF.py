import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC19_lans_nondefaultVRF
]
class TestVrfDatapathNondefaultVRFLan1Lan2(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56491
    Steps:
    Set lan1,lan2 interface with non default vrf on appliance A
    add label and firewall zone to interfaces and verify that lan1/lan2 interface is added with the settings
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.params = {
            "appliance":self.sp1,
           # "lan1"
            self.appA_lan_ifaces[1]:[
                {
                "vrf":self.all_segments[0], #Red
                "zone": self.default_list[0],
                "label": self.all_lan_labels[1],
                "ip": self.sp1_lan_ips[1] #spa lan1 ip
            }],
            #lan2
            self.appA_lan_ifaces[2]:[{
                "vrf": self.all_segments[1], #Green
                "zone": self.default_list[1],
                "label": self.all_lan_labels[2],
                "ip": self.sp1_lan_ips[2] #spa lan2 ip
            }],
        }
    def test_VRF_datapath_TC19_lans_nondefaultVRF(self):
        #Deplyoment page updated in suite setup so only verifying
        self.verify_deployment_params(self.params)
