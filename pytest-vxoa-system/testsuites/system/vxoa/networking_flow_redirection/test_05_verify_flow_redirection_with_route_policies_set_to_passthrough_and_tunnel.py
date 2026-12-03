import lab_credentials
import pytest
import re

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.test_FlowRedirectionRoutePoliciesSetToPassthroughAndTunnel,
    pytest.mark.itest
]
class TestFlowRedirectionWithRoutePoliciesSetToPassthroughAndTunnel(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-60484: Flow Redirection_TCP enabled
                Configure route policy on SP1 & SP2 appliance to put return traffic into SP4 tunnel
                Initiate TCP traffic from TG3 to TG1
    author: <redacted>
    """

    def init(self):
        # Flow
        self.src_tg = 0
        self.dst_tg = 2
        # Route Policies
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'pass-through shaped', 'pass-through', 0],
            [99, 'any', 'any', 'tunnel sp3_sp1', 'pass-through', 2],
            [99, 'any', 'any', 'tunnel sp4_sp1', 'pass-through', 3]
        ]
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 3
        self.fr_cluster = 2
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
        # Verify Flow Details, e.g. route policy, tcp optimized, auto-opt status
        self.verify_fr = True
        self.verify_flow_details = True
        self.expected_traffic = {
            '3': ['99', 'No', 'Policy Routed']
        }
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['sp1_sp3', self.sp1_wan0, self.sp3_wan0, 0],
            ['sp1_sp4', self.sp1_wan0, self.sp4_wan0, 0],
            ['sp3_sp1', self.sp3_wan0, self.sp1_wan0, 1],
            ['sp4_sp1', self.sp4_wan0, self.sp1_wan0, 2]
        ]
        self.no_of_flows =10

    def test_FlowRedirectionRoutePoliciesSetToPassthroughAndTunnel(self):
        self.sp1_sess = self.spsessions[0]
        self.sp2_sess = self.spsessions[1]
        self.sp3_sess = self.spsessions[2]
        self.sp4_sess = self.spsessions[3]
        # CLONE - Flow redirection is happening for unaccelerated tcp flows refer bug id: VXOA-57535
        flag1 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0390') + '_89190'))
        flag2 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0389') + '_88825'))
        if flag1 or flag2:
            self.verify_fr = False

        self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], prio=100)
        self.configFlowRedirection()
        for num, sess in enumerate(self.spsessions):
            sess.execute('clear flow-redirection')

        assert_true(self.verifyClusterStatus(status='OK'))

        self.__configTunnels()
        self.step.genInfo("=============================================================================")
        self.step.genInfo("Flow redirection when route policies is set to passthrough shapped and tunnel")
        self.step.genInfo("=============================================================================")
        self.configRoutePolicies()
        self.configQosPolicies()
        self.configOptPolicies()

        self.systemNetworkMemoryErase()
        self.abortTraffic()
        self.initiateTCPTraffic()
        self.step.genInfo("========================")
        self.step.genInfo("Verify tunnel stats")
        self.step.genInfo("========================")

        tunnel_stats = self.sp3_sess.execute('show tunnel %s stats flow'%self.tunnels[2][0])

        active_tcp_flow = re.findall('.*\s+Active TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_tcp_flow[0]) > 0)

        self.step.genInfo("========================")
        self.step.genInfo("Verify passthrough stats")
        self.step.genInfo("========================")

        passthrough_stats = self.sp1_sess.execute('show pass-through stats flow')
        active_tcp_flow = re.findall(r'.*\s+Active TCP Flow\s+:\s+(\d+)', passthrough_stats)
        assert_true(int(active_tcp_flow[0]) >= 0)

        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster, enabled = False)
        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership, exp_tcp_optimized = 'No')

        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'tunnel sp1_sp4', 'pass-through', 0],
            [99, 'any', 'any', 'tunnel sp3_sp1', 'pass-through', 2],
            [99, 'any', 'any', 'tunnel sp4_sp1', 'pass-through', 3]
        ]
        self.step.genInfo("========================================================")
        self.step.genInfo("Flow redirection when route policies is set to tunnel t1")
        self.step.genInfo("========================================================")

        self.configRoutePolicies()
        self.systemNetworkMemoryErase()
        self.abortTraffic()

        self.tgs[self.src_tg]['tgsess'].execute('ping %s -c 20'%self.tg_eth1[self.dst_tg])
        tunnel_stats = self.sp3_sess.execute('show tunnel %s stats flow' % self.tunnels[2][0])

        active_non_tcp_flow = re.findall('.*\s+Active Non-TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_non_tcp_flow[0]) > 0)

        tunnel_stats = self.sp1_sess.execute('show tunnel %s stats flow' % self.tunnels[0][0])
        active_non_tcp_flow = re.findall('.*\s+Active Non-TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_non_tcp_flow[0]) > 0)

        self.step.genInfo("========================================================")
        self.step.genInfo("Flow redirection when route policies is set to tunnel t2")
        self.step.genInfo("========================================================")

        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'tunnel sp1_sp3', 'pass-through', 0],
            [99, 'any', 'any', 'tunnel sp3_sp1', 'pass-through', 2],
            [99, 'any', 'any', 'tunnel sp4_sp1', 'pass-through', 3]
        ]

        self.configRoutePolicies()
        self.systemNetworkMemoryErase()
        self.abortTraffic()
        self.initiateTCPTraffic(number=self.no_of_flows)
        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster, enabled = False)
        tunnel_stats = self.sp3_sess.execute('show tunnel %s stats flow' % self.tunnels[2][0])

        active_tcp_flow = re.findall('.*\s+Active TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_tcp_flow[0]) >= self.no_of_flows)

        active_accelerated_tcp_flow = re.findall('.*\s+Accelerated TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_accelerated_tcp_flow[0]) >= self.no_of_flows)


        tunnel_stats = self.sp1_sess.execute('show tunnel %s stats flow' % self.tunnels[0][0])
        active_tcp_flow = re.findall('.*\s+Active TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_tcp_flow[0]) >= self.no_of_flows)

        active_accelerated_tcp_flow = re.findall('.*\s+Accelerated TCP Flow\s+:\s+(\d+)', tunnel_stats)
        assert_true(int(active_accelerated_tcp_flow[0]) >= self.no_of_flows)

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

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num, sess in enumerate([self.spsessions[0], self.spsessions[2], self.spsessions[3]]):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount([self.spsessions[0], self.spsessions[2], self.spsessions[3]], 1, loops=30,
                                  interval=15, passthroughinclude=False)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings')
            self.abortTraffic(0)
            deleteTunnel(self.spsessions)
            self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], config=False)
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
