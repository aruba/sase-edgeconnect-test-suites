import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_with_overlay_tests,
    pytest.mark.datapath_overlay_sfw_brm2
]
class TestStatefulFirewallOverlayBridge2(SystemVxoaOverlayStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify statefull firewall in bridge mode 2 overlays.
    author: ekundel
    """
    def init(self):
        # On the 2 port single bridge mode run on bvi0, wan0, lan0
        self.spApplianceMode='bridge'
        self.spServerWan='bvi1'     # Server side is a Bridge mode appliance
        self.spServerLan='bvi1'
        self.spClientWan='wan1'     # Client side is an ILRM appliance
        self.spClientLan='lan1'
        self.tgClient = 'TG4'
        self.tgServer = 'TG2'
        self.secMode=2
        self.appIndexs=['A','B']
        
    def test_StatefulFirewallOverlayBridge2(self):
        self.systemVxoaOverlayStatefullFirewallTemp()
