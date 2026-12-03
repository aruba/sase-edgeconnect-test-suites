import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_overlay_flow_redirection_temp import *


pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection_overlay,
    pytest.mark.itest,
    pytest.mark.flow_redirections_after_cluster_unreachability,
    pytest.mark.flow_redirection_overlay_boost
]
class TestFlowRedirectionAfterClusterUnreachability(SystemVxoaOverlayFlowRedirectionTemp, TestCase):
    """
    VXOA-60480: Flow Redirection After cluster unreachability and alarm when appliance is rebooted
    author: <redacted>
    """

    def init(self):
        # Flow
        self.src_tg = 0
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
        # Set flow-redirection wait-time 500
        self.fr_waittime = 500
        self.verify_flow_details = True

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
        self.app_name = 'Ssh'

        self.route_policies = [
            # [Priority, Source TG, Dest TG, Destination, Fallback, Appliance]
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 0],
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 2],
            [99, 'any', 'any', 'auto-optimize', 'pass-through', 3]
        ]

    def test_FlowRedirectionAfterClusterUnreachability(self):
        self.sp3_sess=self.spsessions[2]
        self.sp4_sess=self.spsessions[3]
        self.configPeerPriority(self.sps[0],peer_sp=self.sp_names[3],prio=100)
        self.configFlowRedirection()
        for num, sess in enumerate(self.spsessions):
            sess.execute('clear flow-redirection')
        self.__configTunnels()
        self.configRoutePolicies()
        #self.configLanSideRoute('disable')
        assert_true(self.verifyClusterStatus(status='OK'))
        self.systemNetworkMemoryErase()
        self.abortTraffic()
        time.sleep(10)
        cmd= 'sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no root@%s'%(lab_credentials.get('root_password'), self.tg_eth1[self.dst_tg])
        self.step.genInfo(cmd)
        self.tgs[self.src_tg]['tgsess'].execute('sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no root@%s'%(lab_credentials.get('root_password'), self.tg_eth1[self.dst_tg]), timeout=120)

        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)
        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership)

        if self.verify_flow_details:
            self.verifyTrafficDetails()


        output = self.sp4_sess.execute("show cluster")
        rows = output.split("\r\n")
        for num, line in enumerate(rows):
            first_char = line.strip()[:1]
            if first_char.isdigit():
                self.step.genInfo("Found cluster peer: %s" % line)
                self.cluster_peer = line.strip().split()[0]
                self.step.genInfo("============================================")
                self.step.genInfo("Remove cluster peer: %s" % self.cluster_peer)
                self.step.genInfo("============================================")
                self.sp4_sess.execute('no cluster peer %s' % self.cluster_peer)
        self.sp4_sess.execute("clear cluster spcp")
        self.sp3_sess.execute("clear cluster spcp")

        self.step.genInfo("Check no cluster is present")
        output = self.sp4_sess.execute("show cluster")
        assert_true('There isn\'t any cluster peer IP defined', output)

        self.step.genInfo("Check cluster is unreachable on peer side")
        time.sleep(60)
        output = self.sp3_sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp4_mgmt1 and status_reg_ex.group(2) == 'Unreachable')

        self.sp4_sess.execute('cluster peer %s' % self.cluster_peer)

        for i in range(0,5):
            output = self.sp4_sess.execute("show cluster")
            status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
            if (status_reg_ex.group(1) == self.sp3_mgmt1 and status_reg_ex.group(2) == 'OK'):
                self.step.genInfo("Clusters are UP")
                break
            elif i < 4:
                time.sleep(5)
            else:
                self.step.genInfo("Clusters are not UP")

        for num, sess in enumerate(self.spsessions):
            sess.execute('clear flow-redirection')


        self.tgs[self.src_tg]['tgsess'].execute(
            'sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no root@%s' %
            (lab_credentials.get('root_password'), self.tg_eth1[self.dst_tg]), timeout=120)


        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)
        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership)

        if self.verify_flow_details:
            self.verifyTrafficDetails()

        #self.tgs[self.src_tg]['tgsess'].sendline('exit')

        self.step.genInfo("===========================================================")
        self.step.genInfo("Reboot appliance and verify alarm is raised appropriately")
        self.step.genInfo("===========================================================")

        self.step.genStep("Reboot Appliance")
        self.sp3_sess.execute('write memory')
        time.sleep(10)

        self.sp3_sess.execute('reboot')
        time.sleep(60)
        json_data = applianceGetBySp(RestURL.ALARM, self.sps[3])
        self.step.genInfo(str(json_data))
        if "Flow redirection cluster peer is down" in (str(json_data)):
            self.step.genInfo("Alarm raised as expected ")
        else:
            self.step.genInfo("Alarm is not raised")

        output = self.sp4_sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp3_mgmt1 and status_reg_ex.group(2) == 'Unreachable')

        session.waitForAppliancesToReboot([self.sp3_sess])
        self.step.genStep("Wait 50 seconds to reboot appliance")
        time.sleep(90)
        self.step.genStep("Regain appliance session")
        self.sp3_sess.close()
        self.sp3_sess = ApplianceSession(self.sps[2])
        self.spsessions[2] = self.sp3_sess
        time.sleep(60)
        output = self.sp3_sess.execute("show cluster")
        status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
        assert_true(status_reg_ex.group(1) == self.sp4_mgmt1 and status_reg_ex.group(2) == 'OK')

        json_data = applianceGetBySp(RestURL.ALARM, self.sps[3])
        self.step.genInfo(str(json_data))
        if not "Flow redirection cluster peer is down" in (str(json_data)):
            self.step.genInfo("Alarm cleared ")
        else:
            self.step.genInfo("Alarm is not cleared")

        for num, sess in enumerate(self.spsessions):
            sess.execute('clear flow-redirection')

        self.tgs[self.src_tg]['tgsess'].execute(
            'sshpass -p %s ssh -o UserKnownHostsFile=/dev/null -o StrictHostKeyChecking=no root@%s' %
            (lab_credentials.get('root_password'), self.tg_eth1[self.dst_tg]), timeout=120)


        if self.verify_fr:
            self.verifyFlowRedirection(self.fr_ownership, self.fr_cluster)
        if self.verify_tcp_acceleration:
            self.verifyTCPAcceleration(self.fr_ownership)

        if self.verify_flow_details:
            self.verifyTrafficDetails()

        self.tgs[self.src_tg]['tgsess'].sendline('exit')

    def __configTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num, sess in enumerate([self.spsessions[0], self.spsessions[2],self.spsessions[3]]):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount([self.spsessions[0], self.spsessions[2],self.spsessions[3]], 1, loops=30, interval=15, passthroughinclude=False)

    def verifyClusterStatus(self, sps = '', status = 'OK'):
        pass_flag = 0
        if sps == '':
            sps= self.spsessions
        for num, sess in enumerate(sps):
            for i in range(0, 5):
                output = sess.execute("show cluster")
                status_reg_ex = re.search('.*\s+(\d{1,3}.\d{1,3}.\d{1,3}.\d{1,3})\s+([a-zA-Z]+)', output)
                if (status_reg_ex.group(2) == status):
                    self.step.genInfo("Clusters are in expected state %s" %status)
                    pass_flag = 1
                    break
                elif i < 4:
                    time.sleep(5)
                else:
                    self.step.genInfo("Clusters are not in expected state %s" %status)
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

            self.step.genStep('Close TGs.')
            clearAllTgInfos(self.tgs)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

