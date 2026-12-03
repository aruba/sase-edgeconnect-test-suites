import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.itest,
    pytest.mark.flow_redirection_with_lan_side_packet_frgamentation
]
class TestFlowRedirectionWithLanSideFragmentation(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-60483: Test Flow redirection with lan side packet fragments
    author: <redacted>
    """

    def init(self):
        # Flow
        self.src_tg = 0
        self.dst_tg = 2
        # Route Policies
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'tunnel sp1_sp4', 'pass-through', 0],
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
        self.verify_flow_details = True
        self.verify_fr = True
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


    def test_FlowRedirectionWithLanSideFragmentation(self):
        self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], prio=100)
        for num, sess in enumerate(self.spsessions):
            sess.execute('clear flow-redirection')

        assert_true(self.verifyClusterStatus(status='OK'))

        self.__configTunnels()
        self.configRoutePolicies()
        self.configQosPolicies()
        self.configOptPolicies()

        self.systemNetworkMemoryErase()
        self.abortTraffic()

        self.step.genInfo("===============================================")
        self.step.genInfo("Flow redirection with lan side packet fragments")
        self.step.genInfo("===============================================")

        self.tgs[self.src_tg]['tgsess'].execute('echo 1 > /proc/sys/net/ipv4/ip_no_pmtu_disc')
        self.tgs[self.src_tg]['tgsess'].execute('ifconfig eth1 mtu 600')
        self.tgs[self.dst_tg]['tgsess'].execute('ping %s -s 1400 -c 10' % self.tg_eth1[self.src_tg])

        self.initiateTCPTraffic(number=10)

        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)

        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership, exp_tcp_optimized = 'No')


        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'tunnel sp1_sp3', 'pass-through', 0],
            [99, 'any', 'any', 'tunnel sp3_sp1', 'pass-through', 2],
            [99, 'any', 'any', 'tunnel sp4_sp1', 'pass-through', 3]
        ]

        self.configRoutePolicies()

        self.src_tg = 2
        self.dst_tg = 0

        self.fr_ownership = 2
        self.fr_cluster = 3

        self.abortTraffic()
        self.initiateTCPTraffic(number=10)


        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster, enabled = False)

        self.src_tg = 0
        self.dst_tg = 2

        self.tgs[self.src_tg]['tgsess'].execute('ifconfig eth1 mtu 1500')
        self.tgs[self.src_tg]['tgsess'].execute('echo 0 > /proc/sys/net/ipv4/ip_no_pmtu_disc')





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
