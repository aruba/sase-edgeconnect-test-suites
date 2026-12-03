import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_overlapping_lan_subnet,
    pytest.mark.overlapping_lan_subnet,
    pytest.mark.test_overlapping_lan_subnet_via_lan0
]
class TestOverlappingLanSubnetViaLan0(SystemVxoaOverlappingLanSubnetTemp, TestCase):
    """
    VXOA-47372: Configure two routes to destination X using LAN0 & LAN1 interfaces with LAN0 lowest priority,
    verify traffic to X egress on LAN0
    author: Roxanne
    """
    def init(self):
        pass

    def test_overlapping_lan_subnet_via_lan0(self):
        self.systemVxoaOverlappingLanSubnetTemp()
