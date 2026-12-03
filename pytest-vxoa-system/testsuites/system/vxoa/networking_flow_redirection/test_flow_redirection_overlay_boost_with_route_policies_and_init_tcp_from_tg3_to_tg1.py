import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.systemtest_flow_redirection_mini_reg,
    pytest.mark.flow_redirection_overlay_boost,
    pytest.mark.TestFlowRedirectionOverlayBoostWithRoutePoliciesAndInitTCPFromTG3ToTG1
]
class TestFlowRedirectionOverlayBoostWithRoutePoliciesAndInitTCPFromTG3ToTG1(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28691: Flow Redirection_Overlay with boost
                Configure route policy on SP1 & SP2 appliance to put return traffic into SP4 tunnel
                Initiate TCP traffic from TG3 to TG1
    author: jhuang
    fix
    """

    def init(self):
        # Flow
        self.src_tg = 2
        self.dst_tg = 0
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 1
        self.fr_cluster = 0
        # Overlay boost
        self.overlay_boost_traffic = True
        # Route Policies
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [10, 0, 2, 'tunnel tunnel_1', 'pass-through', 0],
            [10, 0, 2, 'tunnel tunnel_1', 'pass-through', 1]
        ]
        # Verify Flow Details, e.g. route policy, tcp optimized, auto-opt status
        self.verify_flow_details = True
        self.expected_traffic = {
            '1': ['Enforce Overlay', 'Yes', 'Auto/Policy Routed']
        }

    def test_FlowRedirectionOverlayBoostWithRoutePoliciesAndInitTCPFromTG3ToTG1(self):
        self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[1], prio=100)
        self.systemVxoaOverlayFlowRedirectionTemp()

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[2], peer_sp=self.sp_names[1],config=False)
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

