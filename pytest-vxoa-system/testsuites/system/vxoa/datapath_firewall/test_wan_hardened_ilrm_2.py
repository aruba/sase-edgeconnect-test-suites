import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.datapath_sfw_no_overlay_tests,
    pytest.mark.datapath_wanhd_ilrm2,
    pytest.mark.skip()
]
class TestWanHardeningIlrm2(SystemVxoaStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify wan hardening in inline route mode 2.
    author: ekundel
    """
    def init(self):
        self.nunIntfc = 2
        self.spApplianceMode='ilrm'
        self.spServerWan='wan1'     # Server side is a Bridge mode appliance
        self.spServerLan='lan1'
        self.spClientWan='bvi1'     # Client side is an ILRM appliance
        self.spClientLan='bvi1'
        self.tgClient = 'TG2'
        self.tgServer = 'TG4'
        self.secMode=1
        self.appIndexs=['B','A']
        
    def test_StatefullFirewallWanHardeningIlrm2(self):
        self.systemVxoaStatefullFirewallTemp()
