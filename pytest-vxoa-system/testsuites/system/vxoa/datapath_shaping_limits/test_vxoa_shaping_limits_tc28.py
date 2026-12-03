import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc28
]
class TestShapingLimitstTC28(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64257 : Shaping Limits TC 28:
    Interface Max BW : 1G, System Max BW: 20 Mbps ,License: Back to 100 Mbps, Inbound Shaping: Disabled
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
        self.license_name = '100 Mbps'
        self.inbound_shaping = 'disable'

    def test_vxoa_shaping_limits_tc28(self):
        self.SystemVxoaShapingLimits()



