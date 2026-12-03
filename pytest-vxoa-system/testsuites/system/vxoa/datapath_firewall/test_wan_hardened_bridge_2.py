import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_no_overlay_tests,
    pytest.mark.datapath_wanhd_brm2,
    pytest.mark.skip()
]
class TestWanHardeningBridge2(SystemVxoaStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify wan hardening in bridge mode 2.
    author: ekundel
    """
    def init(self):
        # On the 4 port dual bridge mode run on bvi1, wan1, lan1
        self.spApplianceMode='bridge'
        self.spServerWan='bvi1'
        self.spServerLan='bvi1'
        self.spClientWan='wan1'
        self.spClientLan='lan1'
        self.tgClient = 'TG4'
        self.tgServer = 'TG2'
        self.secMode=1
        self.appIndexs=['A','B']
        
    def test_StatefullFirewallWanHardeningBridge2(self):
        self.systemVxoaStatefullFirewallTemp()
