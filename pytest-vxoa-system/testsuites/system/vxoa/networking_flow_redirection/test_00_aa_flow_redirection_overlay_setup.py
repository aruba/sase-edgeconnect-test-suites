import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.itest,
    pytest.mark.systemtest_flow_redirection_mini_reg,
    pytest.mark.TestFlowRedirectionOverlaySetup
]
class TestFlowRedirectionOverlaySetup(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28412: Flow Redirection_Setup
    author: jhuang
    """

    def test_FlowRedirectionOverlaySetup(self):
        self.before()
        for sp in self.sps:
            self.configPeerPriority(sp=sp,config=False)
        for sess in self.spsessions:
            self.step.genStep('Enable EC license boost for appliance: {}'.format(sess.hostname))
            sess.execute("system eclicense boost bandwidth 100000")
            sess.execute("system eclicense boost enable")


    def tearDown(self):
        pass