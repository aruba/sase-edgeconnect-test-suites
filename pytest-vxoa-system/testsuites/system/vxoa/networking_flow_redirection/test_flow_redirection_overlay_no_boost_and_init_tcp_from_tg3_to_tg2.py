import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.systemtest_flow_redirection_mini_reg,
    pytest.mark.flow_redirection_overlay_no_boost,
    pytest.mark.TestFlowRedirectionOverlayNoBoostInitTCPFromTG3ToTG2
]
class TestFlowRedirectionOverlayNoBoostInitTCPFromTG3ToTG2(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28417: Flow Redirection_Overlay & no boost_Initiate TCP traffic from TG3 to TG2
    author: jhuang
    """

    def init(self):
        # Flow
        self.src_tg = 2
        self.dst_tg = 1
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 0
        self.fr_cluster = 1
        self.verify_fr = False

    def test_FlowRedirectionOverlayNoBoostInitTCPFromTG3ToTG2(self):
        self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[0], prio=100)
        self.systemVxoaOverlayFlowRedirectionTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[0], config=False)
            self.configRoutePolicies('disable')
            self.configQosPolicies('disable')
            self.configOptPolicies('disable')

            if self.overlay_enable:
                self.step.genStep('Remove applied overlay.')
                self.gmsrest.removeApplyOverlay()
                self.gmsrest.delOverlays()
                self.step.genStep('Sleep 15 seconds.')
                time.sleep(15)
                self.step.genStep('Remove ACL')
                self.configACL('disable')
            else:
                self.step.genStep('Remove tunnels')
                deleteTunnel(self.spsessions)

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
