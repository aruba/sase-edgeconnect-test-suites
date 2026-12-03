import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc32,
    pytest.mark.shaping_limits_mini
]
class TestShapingLimitstTC32(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64261 : Shaping Limits TC 32:
    Interface Max BW : 20 Mbps, System Max BW: 2G Mbps ,License: Back to Mini, Inbound Shaping: Enabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 20  # Mbps
        self.interface_in_bw = 20000  # Kbps
        self.system_in_bw = 2000000 # Kbps
        self.direction = 'inbound'
        self.license_name = 'mini'
        self.inbound_shaping = 'enable'

    def test_vxoa_shaping_limits_tc32(self):
        self.SystemVxoaShapingLimits()



