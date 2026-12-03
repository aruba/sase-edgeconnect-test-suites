import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc15
]
class TestShapingLimitstTC15(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64244: Shaping Limits TC 15 :
    Interface Max BW : 1G, System Max BW: 2G ,License: Back to 100Mbps, Inbound Shaping: Enabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 100  # Mbps
        self.interface_in_bw = 1000000  # Kbps
        self.system_in_bw = 2000000  # Kbps
        self.direction = 'inbound'
        self.license_name = '100 Mbps'
        self.inbound_shaping = 'enable'

    def test_vxoa_shaping_limits_tc15(self):
        self.SystemVxoaShapingLimits()



