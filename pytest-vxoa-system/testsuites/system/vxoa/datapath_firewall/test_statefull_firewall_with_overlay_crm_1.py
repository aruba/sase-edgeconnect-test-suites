import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_with_overlay_tests,
    pytest.mark.datapath_sfw_overlay_crm1
]
class TestStatefulFirewallOverlayCrm1(SystemVxoaOverlayStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify statefull firewall in classic router mode 1 overlays.
    author: ekundel
    """
    def init(self):
        self.nunIntfc = 1
        self.spApplianceMode='crm'
        self.spServerWan='wan0'     # Server side is a cassic route mode appliance
        self.spServerLan='wan0'     # no lan interface in crm
        self.spClientWan='wan0'     # Client side is an ILRM appliance
        self.spClientLan='lan0'
        self.tgClient = 'TG3'
        self.tgServer = 'TG5'
        self.secMode=2
        self.appIndexs=['C','B']
        
    def test_StatefulFirewallOverlayCrm1(self):
        self.systemVxoaOverlayStatefullFirewallTemp()
