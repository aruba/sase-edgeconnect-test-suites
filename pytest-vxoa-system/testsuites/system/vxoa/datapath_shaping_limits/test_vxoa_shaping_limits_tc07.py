import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaping_limits,
    pytest.mark.test_vxoa_shaping_limits_tc07,
    pytest.mark.skip()
]
class TestShapingLimitstTC07(SystemVxoaShapingLimitsTemp, TestCase):
    """
    VXOA-64236:Shaping Limits TC 7 :Interface Max BW : 1G, System Max BW: 2G ,License: BasePlus(1000Mbps),
    Inbound Shaping: Disabled
    Tunnel Type: Passthrough & SDWAN
    author: Nithya Veluswamy

    Catagory/Group:
    Feature: Shaping Limits
    Supported Version: <redacted-ip>+
    Keywords: Inbound Shaper
    """
    def init(self):

        self.exp_bw = 50  # Mbps
        self.interface_in_bw = 1000000  # Kbps
        self.system_in_bw = 2000000  # Kbps
        self.direction = 'inbound'
        self.license_name = 'baseplus'
        self.inbound_shaping = 'disable'

    def test_vxoa_shaping_limits_tc07(self):
        self.SystemVxoaShapingLimits()



