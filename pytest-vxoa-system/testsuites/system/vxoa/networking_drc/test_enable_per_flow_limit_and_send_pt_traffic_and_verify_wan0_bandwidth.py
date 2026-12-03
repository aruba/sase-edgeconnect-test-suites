import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_per_flow_limit,
    pytest.mark.TestEnablePerFlowLimitAndSendPTTrafficAndVerifyWan0Bandwidth
]
class TestEnablePerFlowLimitAndSendPTTrafficAndVerifyWan0Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28424: Test and verify inbound pass-through traffic on WAN0 server Ecorg should not be above 1Mbps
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
        self.enable_route_maps = True
        self.spoke_involved = [1]
        self.ports = {
            'tcp': [2153],
            'udp': [5001, 5002]
        }

    def test_EnablePerFlowLimitAndSendPTTrafficAndVerifyWan0Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()