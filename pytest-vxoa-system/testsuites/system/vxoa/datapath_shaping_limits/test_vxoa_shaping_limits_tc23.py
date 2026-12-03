import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc23
]
class TestShapingLimitstTC23(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64252 : Shaping Limits TC 23:
    Interface Max BW : 1G, System Max BW: 20 Mbps ,License: Base, Inbound Shaping: Disabled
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
        self.system_in_bw = 20000 # Kbps
        self.direction = 'inbound'
        self.license_name = 'base'
        self.inbound_shaping = 'disable'

    def test_vxoa_shaping_limits_tc23(self):
        self.SystemVxoaShapingLimits()



