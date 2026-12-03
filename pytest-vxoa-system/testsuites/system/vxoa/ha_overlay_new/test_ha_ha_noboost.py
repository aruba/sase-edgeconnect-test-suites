import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_mini_new,
    pytest.mark.ha_overlay_tunnel_vrf_mini_new,
    pytest.mark.TestHAHANoBoostNew
]
class TestHAHANoBoost(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-30954: Configure HA between two appliances using following configuration & then verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 1

    def test_HAHANoBoost(self):
        self.systemHAVXOAOverlayTemp()



