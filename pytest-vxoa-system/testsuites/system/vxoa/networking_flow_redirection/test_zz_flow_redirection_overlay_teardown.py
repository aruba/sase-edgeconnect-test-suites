import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.itest,
    pytest.mark.systemtest_flow_redirection_mini_reg,
    pytest.mark.TestFlowRedirectionOverlayTeardown
]
class TestFlowRedirectionOverlayTeardown(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28412: Flow Redirection_Setup(Teardown)
    author: jhuang
    """

    def test_FlowRedirectionOverlayTeardown(self):
        self.after()
        # MUST to restore appliance settings.
        self.restoreApplianceSettings()

    def tearDown(self):
        pass