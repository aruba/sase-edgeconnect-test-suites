import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.portalrestsession import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.systemtest_flow_redirection_mini_reg,
    pytest.mark.flow_redirection_opt_tcp_disable,
    pytest.mark.TestFlowRedirectionOptTCPDisableWithRoutePoliciesAndInitTCPFromTG3ToTG1
]
class TestFlowRedirectionOptTCPDisableWithRoutePoliciesAndInitTCPFromTG3ToTG1(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-28678: Flow Redirection_TCP disabled.
                Configure route policy on SP1 & SP2 appliance to put return traffic into SP4 tunnel
                Initiate TCP traffic from TG3 to TG1
                flow redirection should not happen when tcp acceleration disabled. VXOA-57535
    author: jhuang
    fix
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
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 0],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 1],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 2],
            [10, 'any', 'none', 'balanced', 'enable', 'enable', 'disable', 'VXOA-28678', 3]
        ]
        # Verify Flow Details, e.g. route policy, tcp optimized, auto-opt status
        self.verify_flow_details = False
        self.expected_traffic = {
            '1': [10, 'No', 'Auto Routed']
        }

    def test_FlowRedirectionOptTCPDisableWithRoutePoliciesAndInitTCPFromTG3ToTG1(self):
        # CLONE - Flow redirection is happening for unaccelerated tcp flows refer bug id: VXOA-57535
        flag1 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390') + '_89190'))
        flag2 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0389') + '_88825'))
        if flag1 or flag2:
            self.verify_fr = False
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


def _SystemVxoaOverlayFlowRedirectionTemp__verifyFlowRedirection(self, fr_from, fr_to):
        self.step.genStep("Verify Appliance that receives SYN takes the ownership")
        output = self.spsessions[fr_from].execute('show flow-redirection')
        from_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
        self.step.genStep("Flow Redirected on %s, From Peer: %s" % (self.sp_names[fr_from], from_data[0][0]))
        #CLONE - Flow redirection is happening for unaccelerated tcp flows refer bug id: VXOA-57535
        flag1 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390') + '_89190'))
        flag2 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0389') + '_88825'))
        if flag1 or flag2:
            assert_true(int(from_data[0][1]) == 0, "Flow redirection should not happen when tcp acceleration disable in opt policy: VXOA-57535")
        else:
            assert_true(int(from_data[0][1]) > 0)

        self.step.genStep("And the other appliance in cluster redirect flow to owner")
        output = self.spsessions[fr_to].execute('show flow-redirection')
        to_data = re.findall(r'TOTAL:\s*(\d+)\s*(\d+)\s*(\d+)', output, re.M)
        self.step.genStep("Flow Redirected on %s, To Owner: %s" % (self.sp_names[fr_to], to_data[1][0]))
        if flag1 or flag2:
            assert_true(int(from_data[0][1]) == 0, "Flow redirection should not happen when tcp acceleration disable in opt policy: VXOA-57535")
        else:
            assert_true(int(from_data[0][1]) > 0)