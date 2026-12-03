import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_mini,
    pytest.mark.TestHAVXOA55385
]
class TestHAVXOA55385(SystemHAVXOAOverlayTemp, TestCase):
    """ 
 	VXOA-60362 :Automation for CFD vxoa55385: Admin bounce of a Edge HA HA Interface causes some tunnels to not recover,
                requires reboot to recover.
	author: Nithya Veluswamy
    """
    def init(self):
        self.bonding_policy = 1
        self.vxoa55835 = 1

    def test_HAVXOA55385(self):
        self.systemHAVXOAOverlayTemp()

