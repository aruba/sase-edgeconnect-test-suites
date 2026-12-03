import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc17
]
class TestShapingLimitstTC17(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64246 : Shaping Limits TC 17 :
    Interface Max BW : 1G, System Max BW: 2G ,License: 500Mbps, Inbound Shaping: Disabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 500  # Mbps
        self.interface_in_bw = 1000000  # Kbps
        self.system_in_bw = 2000000  # Kbps
        self.direction = 'inbound'
        self.license_name = '500 Mbps'
        self.inbound_shaping = 'disable'

    def test_vxoa_shaping_limits_tc17(self):
        self.SystemVxoaShapingLimits()



