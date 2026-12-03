import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.TestHAHTNoBoostNew
]
class TestHAHTNoBoost(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-31019: Configure HA between two appliances using HT bonding policy & verify functionality.
    author: ytan
    """
    def init(self):
        self.bonding_policy = 3

    def test_HAHTNoBoost(self):
        self.systemHAVXOAOverlayTemp()



