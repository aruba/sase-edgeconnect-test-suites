import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import random
import re

pytestmark = [
    pytest.mark.systemtest_vxoa_flow_redirection,
    pytest.mark.networking_flow_redirection,
    pytest.mark.TestFlowRedirectionFromWebUIOrCLI
]
class TestFlowRedirectionFromWebUIOrCLI(TestCase):
    """
    vxoa-2988:Flow Redirection from Webui/CLI.
    The purpose of this test case is to test Flow Redirection from WebUI/CLI.
    Make sure that flow redirection works properly on mgmt0, mgmt1 and wan0 interface for inline router mode.
    Preconditions:
        Have a 7 node testbed.
        - 3 Ecorg appliances. They can be either router or bridge mode.
        - 2 TGs. One TG on the source and one TG on the Cluster LAN side.
        - One WANEM
        - Verify connectivity from the TGs and the Ecorg appliances
        - Make TCPPERF is functional on all 2 TGs
        - WAN-IF interfaces are not supported when appliance is set to inline router mode.
    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # We will use testbed offshore4-vxb and offshore4-nx1700c to config Flow Redirection
        self.sp_name = ['spa', 'spb', 'spc']
        self.sps = [
            ApMgmGlobals.getApplianceByIndex('a'),
            ApMgmGlobals.getApplianceByIndex('b'),
            ApMgmGlobals.getApplianceByIndex('c')
        ]
        for i, sp in enumerate(self.sps):
            self.step.genInfo('%s: %s' % (self.sp_name[i], sp))
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # We will send traffic from tga to tgb.
        self.tg_name = ['tga2', 'tga', 'tgb']
        self.tgs = createAllTgInfos()
        for i, tg in enumerate(self.tgs):
            self.step.genInfo('%s:%s' % (self.tg_name[i], tg))
        self.flowscli = FlowsCli()
        self.port = ["5001"]
        self.other_app = 'no'

        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        # We will enable Flow Redirection and test on interfaces: wan0, mgmt0, mgmt1.
        self.spa_wan0 = self.tb_para['SP1_APPIP']
        self.spb_wan0 = self.tb_para['SP2_APPIP']
        self.spc_wan0 = self.tb_para['SP3_APPIP']
        self.spb_mgmt1 = self.tb_para['SP2_MGMT1']
        self.spc_mgmt1 = self.tb_para['SP3_MGMT1']
        self.spb_mgmt0 = self.sps[1]['mgmt_addr']
        self.spc_mgmt0 = self.sps[2]['mgmt_addr']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a2b', self.spa_wan0, self.spb_wan0, 0],
            ['a2c', self.spa_wan0, self.spc_wan0, 0],
            ['b2a', self.spb_wan0, self.spa_wan0, 1],
            ['c2a', self.spc_wan0, self.spa_wan0, 2],
        ]
        self.routeMaps = [
            # [Priority, Match Cirteria IP Source, Match Cirteria IP Dest, Destination, Fallback, Appliance]
            [10, self.tgs[0]['datapath_ip'], self.tgs[2]['datapath_ip'], 'tunnel a2c', 'pass-through', 0],
            [10, self.tgs[2]['datapath_ip'], self.tgs[0]['datapath_ip'], 'tunnel c2a', 'pass-through', 2],
        ]
        self.flowRedirections = {
            'mgmt1': ['OK', self.spc_mgmt1, self.spb_mgmt1],
            'mgmt0': ['OK', self.spc_mgmt0, self.spb_mgmt0],
             'wan0': ['OK', self.spc_wan0, self.spb_wan0]
        }

    def __systemNetworkMemoryErase(self):
        self.step.genStep("Use the system network-memory command to erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def __configTunnels(self):
        # On both appliances spa and spb, create tunnel for wan
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto gre" % (tn[0], tn[1], tn[2]))
                    sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num,sess in enumerate(self.spsessions):
            exp_tn = 2 if num==0 else 1
            self.step.genStep("Verify %s tunnels are created and up/active on %s." % (exp_tn, self.sp_name[num]))
            count = 0
            for j in range(10):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count == exp_tn:
                    break
                time.sleep(10)
            assert_equal(count, exp_tn)

    def __configAutoTunnelsAndSubnets(self):
        for sess in self.spsessions:
            self.step.genStep("Enable 'Automatically establish tunnels' and 'Use shared subnet information'")
            sess.execute("system auto-tunnel enable")
            self.step.genStep("Enable 'Use shared subnet information'")
            configSubnetsSharing(sess, 'enable')
            self.step.genStep("Enable 'Automatically include local subnets'")
            configLocalSubnetsSharing(sess, 'enable')

    def __configRoutePolicies(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep('Delete all Route Policies on %s.' % self.sp_name[num])
            deleteRoutePolicies(sess)
            sp_version = getApplianceVersion(sess)
            self.step.genStep('Get %s version: %s' % (self.sp_name[num], sp_version))
            self.step.genStep('Add new Route Policies on %s.' % self.sp_name[num])
            for rp in self.routeMaps:
                if rp[-1] == num:
                    route_idx = 'route-map map1 %s ' % rp[0]
                    scr_ip = re.findall(r'.*\.', rp[1])[0] + '0/24'
                    dst_ip = re.findall(r'.*\.', rp[2])[0] + '0/24'
                    if sp_version == '8.0':
                        route_mat = "match protocol ip %s %s app any dscp any vlan any" % (scr_ip, dst_ip)
                    else:
                        route_mat = "match matchstr src_ip:%s,dst_ip:%s" % (scr_ip, dst_ip)
                    route_dst = 'set %s ' % rp[3]
                    route_fb = "if-down %s" % rp[4] if rp[3] else ""
                    sess.execute(route_idx + 'comment ""')
                    sess.execute(route_idx + route_mat)
                    sess.execute(route_idx + route_dst + route_fb)
                    sess.execute(route_idx + route_dst + route_fb)
                    sess.execute('show route-map map1')

    def __ensureNoAlarms(self):
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Ensure there is no alarms and system is in normal on %s" % self.sp_name[num])
            self.__verifyAlarm(sess, 0)

    def __clearFlowRedirection(self, spsession):
        for ci in self.flowRedirections:
            spsession.execute('flow-redirection disable')
            spsession.execute('no cluster peer %s' % self.flowRedirections[ci][1])
            spsession.execute('no cluster peer %s' % self.flowRedirections[ci][2])

    def __configFlowRedirection(self, interface):
        for j,sess in enumerate(self.spsessions):
            if j >= 1:
                # remove old cluster
                self.__clearFlowRedirection(sess)
                # add new cluster
                sess.execute('cluster interface %s' % interface)
                sess.execute('cluster peer %s' % self.flowRedirections[interface][j])
                sess.execute('flow-redirection enable')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def __verifyClusterState(self, spsession, interface='mgmt1', state_exp='OK'):
        """
        offshore4-VXB (config) # show cluster
        Cluster interface: mgmt1
        Peer IP         State
        -------         -----
        <redacted-ip>       OK
        """
        response = spsession.execute('show cluster')
        assert_equal(interface, re.findall(r'Cluster interface:\s*(\w+)', response, re.M)[0])
        assert_true(response.count(state_exp) >= 1)

    def __sendFlow(self):
        self.step.genStep("Send tcp traffic from tga to tgb on port: %s" % self.port)
        self.step.genInfo("tga: %s" % self.tgs[1])
        self.step.genInfo("tgb: %s" % self.tgs[2])
        sendTrafficsOnPortsByIperf(self.tgs[2], self.tgs[1], self.port, protocol='tcp')

    def __verifyFlow(self):
        self.step.genStep("Verify Flow")
        for num,sess in enumerate(self.spsessions):
            if num==0:
                assert_true(self.flowscli.verifyFlowsCount(sess, expected=1, loops=10, interval=10, ports=self.port))
                self.step.genInfo('Matched flows on %s: %s' % (self.sp_name[num], self.flowscli.flows))
            elif num==1:
                assert_true(self.flowscli.verifyFlowsCount(sess, expected=0, loops=10, interval=10, ports=self.port))
                self.step.genInfo('Matched flows on %s: %s' % (self.sp_name[num], self.flowscli.flows))
                self.step.genStep("Verify Flow Redirection 'To Owner' on %s" % self.sp_name[num])
                self.__verifyFlowRedirection(sess, 1, 1)
            elif num==2:
                assert_true(self.flowscli.verifyFlowsCount(sess, expected=1, loops=10, interval=10, ports=self.port))
                self.step.genInfo('Matched flows on %s: %s' % (self.sp_name[num], self.flowscli.flows))
                self.step.genStep("Verify Flow Redirection 'From Peer' on %s" % self.sp_name[num])
                self.__verifyFlowRedirection(sess, 0, 1)

    def __verifyFlowRedirection(self, spsession, from_to, expected_flow):
        """
        offshore4-VXB (config) # show  flow-redirection

        Flow Redirection is enabled
        Flow Redirection wait time - 50ms

        From Peer       Current Flows   Total Pkts      Total Bytes
        ---------       -------------   ----------      -----------
        <redacted-ip>       0               0               0
                        -------------   ----------      -----------
                TOTAL:  0               0               0

        To Owner        Current Flows   Total Pkts      Total Bytes
        --------        -------------   ----------      -----------
        <redacted-ip>       1               76854           3145960
                        -------------   ----------      -----------
                TOTAL:  1               76854           3145960
        """
        # We will check and verify the TOTAL Current Flows under the From Peer or To Owner have one flow.
        output = spsession.execute('show flow-redirection')
        assert_equal(expected_flow, int(re.findall(r'TOTAL:\s*(\w+)', output, re.M)[from_to]))

    def __verifyNoErrorInLogFile(self, spsession):
        for cmd in ['show log match cluster', 'show log match flow-redirection']:
            response = spsession.execute(cmd)
            self.step.genInfo("Checking if we have any warning or error in the recent logs(latest 50 rows).")
            response = response.split('\r\n')[-50:]
            no_war_err = 0
            for ret in response:
                if len(re.findall("warning|error", ret, re.I)) > 0:
                    self.step.genInfo("Matched Warning/Error: %s" % ret)
                    no_war_err = 1
                    break
            assert_equal(no_war_err, 0)

    def __verifyAlarm(self, spsession, alarm_cnt):
        """
        offshore4-VXB (config) # show alarms outstanding
        #   Seq  Date                Type  Sev A Source             Description
        --- ---- ------------------- ----- --- - ------------------ -----------------
          1    1 2016/08/30 18:38:48    SW WAR N system             Admin password is not yet changed
        offshore4-VXB (config) # show alarms summary
        Alarm Summary counts:
         Outstanding Alarms: 1

         Critical Alarms:    0
         Major Alarms:       0
         Minor Alarms:       0
         Warning Alarms:     1

         Tunnel Alarms:      0  Traffic Class Alarms: 0
         Equipment Alarms:   0  Software Alarms: 1
        """
        spsession.execute("show alarms outstanding")
        response = spsession.execute("show alarms summary")
        alarm_act = re.findall(r'Outstanding Alarms:\s*(\d+)', response, re.M)[0]
        self.step.genInfo("Outstanding Alarms: %s, Expected: %s" % (alarm_act, alarm_cnt))
        assert_true(int(alarm_act) <=1 or int(alarm_act)<=int(alarm_cnt))

    def test_FlowRedirectionFromWebUIOrCLI(self):
        # Erase network memory
        self.__systemNetworkMemoryErase()
        # Config Tunnels
        self.__configTunnels()
        # Config Auto Tunnels and Subnets
        self.__configAutoTunnelsAndSubnets()
        # Config Route Policies
        self.__configRoutePolicies()
        # Ensure no alarms
        self.__ensureNoAlarms()
        self.step.genStep("Applied PBR g32vxbwan0 on 3750B-G3. The Policy Based Route points to vxb wan0.")
        # Telnet to 3750B router to config and apply PBR g32vxbwan0 on 3750B-G3, it's done.
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)
        # Test Flow Redirection
        for interface in self.flowRedirections:
            self.step.genStep("Test Flow Redirection on interface: %s" % interface)
            # Config Flow Redirection
            self.__configFlowRedirection(interface)
            # Verify Cluster State on spb and spc
            self.step.genStep("Verify Cluster State on spb")
            self.__verifyClusterState(self.spsessions[1], interface, self.flowRedirections[interface][0])
            self.step.genStep("Verify Cluster State on spc")
            self.__verifyClusterState(self.spsessions[2], interface, self.flowRedirections[interface][0])
            # Send Traffic
            self.step.genStep("Launch traffic and ensure traffic redirected to the attached appliance(s) accordingly.")
            self.__sendFlow()
            # Sleep 30 seconds
            self.step.genStep("Sleep 30 seconds")
            time.sleep(30)
            # Verify Flow
            self.__verifyFlow()
            # Verify no waring or error in log
            self.__verifyNoErrorInLogFile(self.spsessions[1])
            self.__verifyNoErrorInLogFile(self.spsessions[2])
            # Abort Traffic
            abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])
        
    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])
            clearAllTgInfos(self.tgs)
            #resetTunnel(self.spsessions, self.sps)
            for num, sess in enumerate(self.spsessions):
                deleteRoutePolicies(sess)
                if num >= 1:
                    self.__clearFlowRedirection(sess)
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)