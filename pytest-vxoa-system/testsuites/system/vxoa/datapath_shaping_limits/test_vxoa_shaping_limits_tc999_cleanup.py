import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc999_cleanup,
    pytest.mark.shaping_limits_mini
]
class TestShapingLimitstTC999(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64272 : Shaping Limits TC 999 Cleanup

    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):
        self.peer_appliance = self.sps[1]
        self.peer_interface_out_bw = 1000000  # Kbps
        self.peer_system_out_bw = 2000000  # Kbps
        self.peer_interface_in_bw = 1000000  # Kbps
        self.peer_system_in_bw = 2000000  # Kbps
        self.peer_license_name = "baseplus"

    def test_vxoa_shaping_limits_tc999_cleanup(self):
        self.update_deployment_bw_lic(sp=self.peer_appliance, interface=self.interface,
                                      int_in_bw=self.peer_interface_in_bw,
                                      sys_in_bw=self.peer_system_in_bw, int_out_bw=self.peer_interface_out_bw,
                                      sys_out_bw=self.peer_system_out_bw, ec_license=self.peer_license_name,
                                      inbound_shaping='disable')

        self.removeBIO()




