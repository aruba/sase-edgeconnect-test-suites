import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestEnableShaperInboundWanThatDoesNotExist
]
class TestEnableShaperInboundWanThatDoesNotExist(SystemVxoaShaperInboundTemp, TestCase):
    """
    vxoa-3295:CLI - Enable shaper inbound wan1 where wan1 doesn't exist
    Enable shaper inbound wan1 where wan1 doesn't exist , verify no shaper is created in the WebUI
    author: jhuang
    """
    def init(self):
        self.wan_names = ['wan3']
        self.config_item = 'enable'
        self.rest_key = 'enable'

    def verifyConfigOrError(self, interface=None, response=None):
        # Get available inbound shapers
        inbound_shapers = self.getInboundShapersByRest()
        # Check invalid Interface should NOT be in the inbound shaper lists
        self.step.genStep("Check %s should NOT be in the inbound shaper lists: %s" % (interface, inbound_shapers))
        assert_true(interface not in inbound_shapers)

    def test_EnableShaperInboundWanThatDoesNotExist(self):
        self.systemVxoaShaperInboundTemp()