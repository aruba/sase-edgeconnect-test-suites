import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.flow_redirection_opt_tcp_enable,
    pytest.mark.TestFlowRedirectionOptTCPEnableWithRoutePoliciesAndInitTCPFromTG3ToTG1
]
class TestFlowRedirectionOptTCPEnableWithRoutePoliciesAndInitTCPFromTG3ToTG1(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28777: Flow Redirection_TCP enabled
                Configure route policy on SP1 & SP2 appliance to put return traffic into SP4 tunnel
                Initiate TCP traffic from TG3 to TG1
    author: jhuang
    """

    def init(self):
        # Flow
        self.src_tg = 2
        self.dst_tg = 0
        # Route Policies
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [10, 0, 2, 'tunnel sp1_sp4', 'pass-through', 0],
            [10, 0, 2, 'tunnel sp2_sp4', 'pass-through', 1]
        ]
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 1
        self.fr_cluster = 0
        # Overlay
        self.overlay_enable = False
        # Opt Policies
        self.opt_policies = [
            # [Priority, Match, Protocol, Network, Payload, Header, TCP, Comment, Appliance]
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28777', 0],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28777', 1],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28777', 2],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'enable', 'VXOA-28777', 3]
        ]
        #self.beyond_9520 = compareApplianceVersion(self.spsessions[0], '<redacted-ip>')
        # Verify Flow Details, e.g. route policy, tcp optimized, auto-opt status
        self.verify_flow_details = True
        # if self.beyond_9520:
        #     self.expected_traffic = {
        #         '1': ['Enforce Return Path', 'Yes', 'Auto Routed - Route Policy Override']
        #     }
        # else:
        #     self.expected_traffic = {
        #         '1': ['Enforce Overlay', 'Yes', 'Auto Routed - Route Policy Override']
        #     }
        self.expected_traffic = {
            '1': [10, 'Yes', 'Auto Routed - Route Policy Override']
        }
    def test_FlowRedirectionOptTCPEnableWithRoutePoliciesAndInitTCPFromTG3ToTG1(self):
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

