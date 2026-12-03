import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc12
]
class TestShapingLimitstTC12(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64241: Shaping Limits TC 12 :
    Interface Max BW : 1G, System Max BW: 20Mbps ,License: Back to Mini(50Mbps), Inbound Shaping: Enabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 20  # Mbps
        self.interface_in_bw = 1000000  # Kbps
        self.system_in_bw = 20000  # Kbps
        self.direction = 'inbound'
        self.license_name = 'mini'
        self.inbound_shaping = 'enable'

    def test_vxoa_shaping_limits_tc12(self):
        self.SystemVxoaShapingLimits()



