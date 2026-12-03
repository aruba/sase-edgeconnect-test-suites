import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common,
    pytest.mark.TestHAHTNoBoost
]
class TestHAHTNoBoost(SystemHAVXOAOverlayTemp, TestCase):
    """
    VXOA-31019: Configure HA between two appliances using HT bonding policy & verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 3

    def test_HAHTNoBoost(self):
        self.systemHAVXOAOverlayTemp()



