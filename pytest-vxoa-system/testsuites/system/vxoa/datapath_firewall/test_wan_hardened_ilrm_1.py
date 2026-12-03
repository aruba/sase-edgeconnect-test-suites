import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_datapath_sfw_tests,
    pytest.mark.systemtest_datapath_sfw_ILRM_mini_reg,
    pytest.mark.datapath_sfw_no_overlay_tests,
    pytest.mark.datapath_wanhd_ilrm1,
    pytest.mark.skip()
]
class TestWanHardeningIlrm1(SystemVxoaStatefullFirewallTemp, TestCase):
    """
    vxoa-:Verify wan hardening inline route mode 1.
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
        self.secMode=1
        self.appIndexs=['B','A']
        
    def test_StatefullFirewallWanHardeningIlrm1(self):
        self.systemVxoaStatefullFirewallTemp()
