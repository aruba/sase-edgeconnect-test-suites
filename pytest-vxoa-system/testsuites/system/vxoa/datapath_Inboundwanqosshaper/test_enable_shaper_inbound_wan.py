import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestEnableShaperInboundWan
]
class TestEnableShaperInboundWan(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3289:CLI - Enable shaper inbound wan
    Enable shaper inbound wan , verify in the WebUI
    author: jhuang
    """
    def init(self):
        self.config_item = 'enable'
        self.rest_key = 'enable'

    def verifyConfigOrError(self, interface=None, response=None):
        # Get available inbound shapers
        inbound_shapers = self.getInboundShapersByRest()
        # Check valid Interface should be in the inbound shaper lists
        self.step.genStep("Check %s should be in the inbound shaper lists: %s" % (interface, inbound_shapers))
        assert_true(interface in inbound_shapers)
        # Also check the enable value should be True
        enable_status = inbound_shapers[interface][self.rest_key]
        self.step.genStep("%s enable status: %s" % (interface, enable_status))
        assert_true(enable_status)

    def test_EnableShaperInboundWan(self):
        self.systemVxoaShaperInboundTemp()