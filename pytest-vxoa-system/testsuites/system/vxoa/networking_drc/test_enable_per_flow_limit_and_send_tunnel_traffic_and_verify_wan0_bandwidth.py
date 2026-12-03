import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_per_flow_limit,
    pytest.mark.TestEnablePerFlowLimitAndSendTunnelTrafficAndVerifyWan0Bandwidth
]
class TestEnablePerFlowLimitAndSendTunnelTrafficAndVerifyWan0Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28423: Test and verify inbound tunnel traffic on WAN0 server Ecorg should not be above 1Mbps

    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga1', 'offshore6-tgb1', 'offshore6-tgd1']
        self.monitor_if = 'wan0'
        self.enable_idrc = False
        self.disable_boost = False
        self.expected_kbps = [1200, 1200, 1200]
        self.overlay_enable = True
        self.overlay_bonding_policy = 2
        self.overlay_traffic_class = 1
        self.enable_qos_per_flow_maximum_rate_control = True
        self.qos_per_flow_maximum_rate_control = 1000
        self.spoke_involved = [0]
        self.ports = {
            'tcp': [2153],
            'udp': [5001, 5002]
        }

    def test_EnablePerFlowLimitAndSendTunnelTrafficAndVerifyWan0Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()