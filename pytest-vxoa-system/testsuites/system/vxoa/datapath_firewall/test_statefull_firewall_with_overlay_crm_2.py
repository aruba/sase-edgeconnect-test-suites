import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_with_overlay_tests,
    pytest.mark.datapath_sfw_overlay_crm2
]
class TestStatefulFirewallOverlayCrm2(SystemVxoaOverlayStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify statefull firewall in classic router mode 2 overlays.
    author: ekundel
    """
    def init(self):
        self.nunIntfc = 1
        self.spApplianceMode='crm'
        self.spServerWan='wan1'     # Server side is a cassic route mode appliance
        self.spServerLan='wan1'     # no lan interface in crm
        self.spClientWan='wan1'     # Client side is an ILRM appliance
        self.spClientLan='lan1'
        self.tgClient = 'TG4'
        self.tgServer = 'TG6'
        self.secMode=2
        self.appIndexs=['C','B']
        
    def test_StatefulFirewallOverlayCrm2(self):
        self.systemVxoaOverlayStatefullFirewallTemp()
