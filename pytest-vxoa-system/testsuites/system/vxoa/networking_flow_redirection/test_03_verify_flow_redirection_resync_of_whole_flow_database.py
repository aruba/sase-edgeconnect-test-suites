import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_overlay_flow_redirection_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.itest,
    pytest.mark.flow_redirection_resync_of_whole_flow_database
]
class TestFlowRedirectionAfterResyncOfWholeDatabase(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-60482: Flow Redirection after resync of whole database
    author: <redacted>
    """

    def init(self):
        # Flow
        self.src_tg = 0
        self.dst_tg = 2
        # Flow Redirection Ownership and Cluster
        self.fr_ownership = 3
        self.fr_cluster = 2
        # Overlay boost
        self.overay_enable = False
        # self.overlay_boost_traffic = True
        # Verify traffic is optimized with TCP acceleration
        self.verify_tcp_acceleration = True
        # Set flow-redirection wait-time 500
        self.fr_waittime = 500
        self.verify_fr = True
        self.verify_flow_details = True
        self.app_name = "Ms_messenger"
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['sp1_sp3', self.sp1_wan0, self.sp3_wan0, 0],
            ['sp1_sp4', self.sp1_wan0, self.sp4_wan0, 0],
            ['sp3_sp1', self.sp3_wan0, self.sp1_wan0, 1],
            ['sp4_sp1', self.sp4_wan0, self.sp1_wan0, 2]
        ]
        self.expected_traffic = {
            '0': ['99', 'Yes', 'Auto Routed']
        }
        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 0],
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 1],
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 2],
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 3]
        ]

    def test_FlowRedirectionAfterResyncOfWholeDatabase(self):
        self.sp1_sess = self.spsessions[0]
        self.sp2_sess = self.spsessions[1]
        self.sp3_sess = self.spsessions[2]
        self.sp4_sess = self.spsessions[3]
        self.configPeerPriority(self.sps[0], peer_sp=self.sp_names[3], prio=100)
        self.__configTunnels()
        assert_true(self.__verifyClusterStatus(status='OK'))
        self.systemNetworkMemoryErase()
        self.configRoutePolicies()
        self.abortTraffic()

        self.sp1_sess.execute('tunbug 741qqq')
        self.sp2_sess.execute('tunbug 741qqq')
        self.sp1_sess.sendline('tunbug')
        self.sp1_sess.sendline('7')
        self.sp1_sess.sendline('2')
        self.sp1_sess.sendline('g')
        self.sp1_sess.expect('\(type \'yes\' to continue\):')
        self.sp1_sess.sendline('yes')
        self.sp1_sess.sendline('q')
        self.sp1_sess.sendline('q')
        self.sp1_sess.sendline('q')
        for i in range(0,5):
            output = self.sp1_sess.execute('tunbug 740qqq')
            owned_flows = re.search('.*\s+Owned flows\s+:\s+(\d+)', output)
            if owned_flows:
                assert_true(int(owned_flows.group(1)) >= 7980)
                break

        #owned_flows = re.search('.*\s+Owned flows\s+:\s+(\d+)', output)
        self.sp1_sess.execute('tunbug 748qqq')
        time.sleep(5)
        output = self.sp2_sess.execute('tunbug 740qqq')
        fred_entries = re.search('.*\s+Entries added\s+:\s+(\d+)',output)
        assert_true(int(fred_entries.group(1)) >= 7980)

        self.sp1_sess.sendline('tunbug')
        self.sp1_sess.sendline('7')
        self.sp1_sess.sendline('2')
        self.sp1_sess.sendline('h')
        self.sp1_sess.expect('\(type \'yes\' to continue\):')
        self.sp1_sess.sendline('yes')
        self.sp1_sess.sendline('q')
        self.sp1_sess.sendline('q')
        self.sp1_sess.sendline('q')
        time.sleep(30)
        for i in range(0, 5):
            output = self.sp1_sess.execute('tunbug 740qqq')
            owned_flows = re.search('.*\s+Owned flows\s+:\s+(\d+)', output)
            if owned_flows:
                assert_true(int(owned_flows.group(1)) == 0)
                break

        self.sp1_sess.execute('tunbug 748qqq')
        time.sleep(30)
        for i in range(0, 5):
            output = self.sp2_sess.execute('tunbug 740qqq')
            fred_entries = re.search('.*\s+Entries added\s+:\s+(\d+)', output)
            if fred_entries:
                assert_true(int(fred_entries.group(1)) >= 7980)
                break

        fred_entries_deleted = re.search('.*\s+Entries deleted\s+:\s+(\d+)', output)
        assert_true(int(fred_entries_deleted.group(1)) >= 7980)

        self.sp1_sess.execute('tunbug 741qqq')
        self.sp2_sess.execute('tunbug 741qqq')

        self.abortTraffic()
        self.initiateTCPTraffic()
        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)
        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership)

        if self.verify_flow_details:
            self.verifyTrafficDetails()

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

    def __verifyClusterStatus(self, sps='', status='OK'):
        pass_flag = 0
        if sps == '':
            sps = self.spsessions
        for num, sess in enumerate(sps):
            for i in range(0, 5):
                output = sess.execute("show cluster")
                status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
                if (status_reg_ex.group(2) == status):
                    self.step.genInfo("Clusters are in expected state %s" % status)
                    pass_flag = 1
                    break
                elif i < 4:
                    time.sleep(5)
                else:
                    self.step.genInfo("Clusters are not in expected state %s" % status)
        return pass_flag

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

