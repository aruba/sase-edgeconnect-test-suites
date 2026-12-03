import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.flow_redirection_opt_tcp_enable,
    pytest.mark.TestFlowRedirectionOptTCPEnableAndInitTCPFromTG2ToTG3
]
class TestFlowRedirectionOptTCPEnableAndInitTCPFromTG2ToTG3(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28775: Flow Redirection_TCP enabled_Initiate TCP traffic from TG2 to TG3

    author: jhuang
    """

    def init(self):
        # Flow
        self.src_tg = 1
        self.dst_tg = 2
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 3
        self.fr_cluster = 2
        # Overlay
        self.overlay_enable = False
        # Opt Policies
        self.opt_policies = [
            # [Priority, Match, Protocol, Network, Payload, Header, TCP, Comment, Appliance]
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28775', 0],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28775', 1],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28775', 2],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28775', 3]
        ]
        # Verify traffic is optimized with TCP acceleration
        self.verify_tcp_acceleration = True

    def test_FlowRedirectionOptTCPEnableAndInitTCPFromTG2ToTG3(self):
        self.configPeerPriority(self.sps[1], peer_sp=self.sp_names[3], prio=100)
        self.systemVxoaOverlayFlowRedirectionTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[1], peer_sp=self.sp_names[3], config=False)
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



