import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc03,
    pytest.mark.shaping_limits_mini

]
class TestShapingLimitstTC03(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64232:Shaping Limits TC 3 : Interface Max BW : 1G, System Max BW: 2G ,License: Base Plus(1000 Mbps),
    Inbound Shaping: Enabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 1000  # Mbps
        self.interface_in_bw = 1000000  # Kbps
        self.system_in_bw = 2000000  # Kbps
        self.direction = 'inbound'
        self.license_name = 'baseplus'
        self.inbound_shaping = 'enable'

    def test_vxoa_shaping_limits_tc03(self):
        self.SystemVxoaShapingLimits()



