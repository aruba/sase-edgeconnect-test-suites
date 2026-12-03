import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *
from api.common.vrcli import *

pytestmark = [
    pytest.mark.systemtest_vxoa_intra_segment_flow_redirection,
    pytest.mark.test_zz_intra_segment_flow_redirection_teardown
]
class TestZzIntraSegmentFlowRedirectionpSuiteTeardown(VxoaIntraSegmentFlowRedirectionVrfTemp, TestCase):
    """
    VXOA-58550: Testcase to cleanup environment after flow redirection Feature Test.
    author: gboga
    Feature: intra_segment_flow_redirection
    test steps:
            1. Remove vrrp on appliance A and B
            2. Remove flow redirection on appliance A and B
            3. Remove peer priority on appliance D
            4. delete zones
            5. Delete segments and BIO
    supported version: 9.4.1
    """

    def test_zz_intra_segment_flow_redirection_teardown(self):

        self.step.genStep('Remove vrrp on appliance A and B')
        self.removeVRRPByRest(self.sps[0:2])
        self.step.genStep('Remove flow redirection on appliance A and B')
        self.removeFlowRedirection(self.sps[0:2])
        self.step.genStep('Remove peer priority on appliance D')
        self.removePeerPriority([self.sps[3]])
        self.step.genStep('Delete firewall zones')
        self.delete_zones()
        self.step.genStep('Delete segments and BIO')
        self.delete_segments()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()

    def tearDown(self):
        self.step.genInfo("teardown")