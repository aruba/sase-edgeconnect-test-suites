import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_mini,
    pytest.mark.TestHAHANoBoost
]
class TestHAHANoBoost(SystemHAVXOAOverlayTemp, TestCase):
    """
    VXOA-30954: Configure HA between two appliances using following configuration & then verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 1

    def test_HAHANoBoost(self):
        self.systemHAVXOAOverlayTemp()



