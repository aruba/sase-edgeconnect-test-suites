import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp

pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_new,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.test_ha_ha_noboost_change_tcpmss_new
]
class TestHAHANoBoostChangeTcpmss(SystemHAVXOAOverlayNewTemp, TestCase):
    """
    VXOA-32016: Change Max TCP MSS and test with edge HA.
    author: lyang
    """
    def init(self):
        self.bonding_policy = 1
        self.sp1_default_max_tcp_mss = '9000'
        self.sp2_default_max_tcp_mss = '9000'
        self.sp1_max_tcp_mss = 1200
        self.sp2_max_tcp_mss = 1200

    def before(self):
        self.configMaxTcpMss(self.spsessions[0], self.sp1_max_tcp_mss)
        self.configMaxTcpMss(self.spsessions[1], self.sp2_max_tcp_mss)

    def tearDown_Case(self):
        self.configMaxTcpMss(self.spsessions[0], self.sp1_default_max_tcp_mss)
        self.configMaxTcpMss(self.spsessions[1], self.sp2_default_max_tcp_mss)

    def configMaxTcpMss(self, sps, max_tcp_mss):
        self.step.genStep('Config max-tcp-mss on appliance: %s.' % max_tcp_mss)
        if max_tcp_mss is None:
            max_tcp_mss = "9000"
        sps.execute("system max-tcp-mss %s" % max_tcp_mss)

    def test_ha_ha_noboost_change_tcpmss(self):
        self.systemHAVXOAOverlayTemp()



