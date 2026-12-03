import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_mini_new,
    pytest.mark.ha_overlay_tunnel_vrf_mini_new,
    pytest.mark.TestHAVXOA55385New
]
class TestHAVXOA55385(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-60362 :Automation for CFD vxoa55385: Admin bounce of a Edge HA HA Interface causes some tunnels to not recover,
                requires reboot to recover.
    """
    def init(self):
        self.bonding_policy = 1
        self.vxoa55835 = 1

    def test_aa_vxoa_55385(self):
        self.systemHAVXOAOverlayTemp()

