import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_with_overlay_tests,
    pytest.mark.datapath_sfw_overlay_brm1
]
class TestStatefulFirewallOverlayBridge1(SystemVxoaOverlayStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify statefull firewall in bridge mode1 overlays.
    author: ekundel
    """
    def init(self):
        # On the 2 port single bridge mode run on bvi0, wan0, lan0
        self.spApplianceMode='bridge'
        self.spServerWan='bvi0'     # Server side is a Bridge mode appliance
        self.spServerLan='bvi0'
        self.spClientWan='wan0'     # Client side is an ILRM appliance
        self.spClientLan='lan0'
        self.tgClient = 'TG3'
        self.tgServer = 'TG1'
        self.secMode=2
        self.appIndexs=['A','B']
        
    def test_StatefulFirewallOverlayBridge1(self):
        self.systemVxoaOverlayStatefullFirewallTemp()
