import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan0Bandwidth,
    pytest.mark.skip()
]
class TestEnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan0Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28306: Configure bandwidth value on wan0 and wan1 to 2Mbps,
                monitor wan0 interface,
                verify the incoming tunnel bandwidth with DRC enable and HA overlay with Cross Connect primary on wan0
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga1', 'offshore6-tgb1', 'offshore6-tgd1']
        self.monitor_if = 'wan0'
        self.expected_kbps = [1000, 1000, 2000]
        self.overlay_enable = True
        self.overlay_bonding_policy = 1
        self.overlay_cross_connect = True

    def test_EnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan0Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()