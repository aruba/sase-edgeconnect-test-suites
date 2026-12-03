import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_link_idrc,
    pytest.mark.networking_drc,
    pytest.mark.TestEnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan1Bandwidth,
    pytest.mark.skip()
]
class TestEnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan1Bandwidth(SystemVxoaLinkIDRCTemp, TestCase):
    """
    VXOA-28309: Configure bandwidth value on wan0 and wan1 to 2Mbps,
                monitor wan1 interface,
                verify the incoming tunnel bandwidth with DRC enable and HA overlay with Cross Connect primary on wan1
    author: jhuang
    """

    def init(self):
        self.tg_names = ['offshore6-tga2', 'offshore6-tgb2', 'offshore6-tgd2']
        self.monitor_if = 'wan1'
        self.expected_kbps = [1000, 1000, 2000]
        self.overlay_enable = True
        self.overlay_bonding_policy = 1
        self.overlay_cross_connect = True

    def test_EnableLinkIDRCAndHAOverlayWithCrossConnectAndVerifyWan1Bandwidth(self):
        self.systemVxoaLinkIDRCTemp()