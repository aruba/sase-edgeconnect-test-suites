import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_ILRM_mini_reg,
    pytest.mark.datapath_sfw_with_overlay_tests,
    pytest.mark.datapath_sfw_overlay_ilrm1
]
class TestStatefulFirewallOverlayIlrm1(SystemVxoaOverlayStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify statefull firewall inline route mode 1 overlays.
    author: ekundel
    """
    def init(self):
        self.nunIntfc = 1
        self.spApplianceMode='ilrm'
        self.spServerWan='wan0'     # Server side is a Bridge mode appliance
        self.spServerLan='lan0'
        self.spClientWan='bvi0'     # Client side is an ILRM appliance
        self.spClientLan='bvi0'
        self.tgClient = 'TG1'
        self.tgServer = 'TG3'
        self.secMode=2
        self.appIndexs=['B','A']
        
    def test_StatefulFirewallOverlayIlrm1(self):
        self.systemVxoaOverlayStatefullFirewallTemp()
