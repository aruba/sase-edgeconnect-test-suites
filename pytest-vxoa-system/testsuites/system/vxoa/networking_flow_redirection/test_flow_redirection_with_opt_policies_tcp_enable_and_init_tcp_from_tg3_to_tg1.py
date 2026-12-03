import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.flow_redirection_opt_tcp_enable,
    pytest.mark.TestFlowRedirectionOptTCPEnableAndInitTCPFromTG3ToTG1
]
class TestFlowRedirectionOptTCPEnableAndInitTCPFromTG3ToTG1(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28774: Flow Redirection_TCP enabled_Initiate TCP traffic from TG3 to TG1

    author: jhuang
    """

    def init(self):
        # Flow
        self.src_tg = 2
        self.dst_tg = 0
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 1
        self.fr_cluster = 0
        # Overlay
        self.overlay_enable = False
        # Opt Policies
        self.opt_policies = [
            # [Priority, Match, Protocol, Network, Payload, Header, TCP, Comment, Appliance]
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28774', 0],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28774', 1],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28774', 2],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28774', 3]
        ]
        # Verify traffic is optimized with TCP acceleration
        self.verify_tcp_acceleration = True

    def test_FlowRedirectionOptTCPEnableAndInitTCPFromTG3ToTG1(self):
        self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[1], prio=100)
        self.systemVxoaOverlayFlowRedirectionTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[1], config=False)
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


