import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.datapath_sanity_vrrp,
    pytest.mark.TestConfigureVrrpBetweenApplianceAndRouter
]
class TestConfigureVrrpBetweenApplianceAndRouter(TestCase):
    """
    vxoa-3630:VRRP - Configure VRRP between appliance & router (or between two appliances) with flow-redirection
    author: jhuang
    """

    def setUp(self):
        self.tCli = TunnelsCli()
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # SPs
        self.sp_names = ['offshore3-vxa', 'offshore3-vxb', 'offshore3-vxb2']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tg_names = ['offshore3-tga2', 'offshore3-tga', 'offshore3-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # Flow helper
        self.fCli = FlowsCli()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.spa_wan = self.tb_para['vxa-wan0-ip']
        self.spb_wan = self.tb_para['vxb-wan0-ip']
        self.spc_wan = self.tb_para['vxb2-wan0-ip']
        self.vrrp_wan = self.tb_para['VRRP_W']
        self.vrrp_lan = self.tb_para['VRRP_L']
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Appliance]
            ['a_b', self.spa_wan, self.spb_wan, 0],
            ['a_b2', self.spa_wan, self.spc_wan, 0],
            ['b_a', self.spb_wan, self.spa_wan, 1],
            ['b2_a', self.spc_wan, self.spa_wan, 2],
        ]
        self.vrrp = [
            # [Group ID, Interface, Virtual IP, Priority, Appliance]
            [10, 'wan0', self.vrrp_wan, 130, 1],
            [11, 'lan0', self.vrrp_lan, 130, 1],
            [10, 'wan0', self.vrrp_wan, 128, 2],
            [11, 'lan0', self.vrrp_lan, 128, 2]
        ]
        self.exp_ret = ['a_b', 'a_b2']
        self.other_app = 'no'
        self.ports = ["5001"]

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
            self.step.genStep("Create tunnels on appliance %s." % self.sp_names[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto udp" % (tn[0], tn[1], tn[2]))
                    #sess.execute("interface tunnel %s ipsec enable" % tn[0])
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Tunnels are created and up/active
        for num,sess in enumerate(self.spsessions):
            exp_tn = 2 if num==0 else 1
            self.tCli.verifyTunnelsUpCount(sess, max_tun=exp_tn, loops=30, interval=10, passthroughinclude=False)

    def __deleteVRRP(self, sp):
        self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
        output = self.spsessions[sp].execute('show vrrp brief')
        lines = output.split("\r\n")
        lines_count = len(lines)
        for j in range(lines_count):
            row = lines[j].strip().split()
            if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))

    def __addVRRP(self, sp):
        self.step.genStep('Add new VRRP configuration on %s.' % self.sp_names[sp])
        for rp in self.vrrp:
            if rp[-1] == sp:
                self.spsessions[sp].execute('interface %s vrrp %s ip %s' % (rp[1], rp[0], rp[2]))
                self.spsessions[sp].execute('interface %s vrrp %s priority %s' % (rp[1], rp[0], rp[3]))
                self.spsessions[sp].execute('interface %s vrrp %s admin up' % (rp[1], rp[0]))

    def __verifyVRRP(self):
        self.step.genStep("Check and Verify VRRP master/slave")
        for sp in range(1, 3):
            self.step.genInfo("Verify on %s" % self.sps[sp]['name'])
            output = self.spsessions[sp].execute('show vrrp brief')
            if sp==1:
                count = output.count("master")
                assert_equal(count, 2)
            elif sp==2:
                count = output.count("backup")
                assert_equal(count, 2)

    def __configVRRP(self):
        # Add VRRP on spb and spc
        for sp in range(1, 3):
            self.__deleteVRRP(sp)
            self.__addVRRP(sp)
        self.step.genInfo("Sleep 120 seconds to wait for VRRP take into effect.")
        time.sleep(120)
        self.__verifyVRRP()

    def __sendFlow(self):
        # self.step.genStep('Send traffic from tga to tgb with ping')
        # pinging(self.tgs[1], self.tgs[2])
        self.step.genStep('Send traffic from tga to tgb with iperf')
        sendTrafficsOnPortsByIperf(self.tgs[2], self.tgs[1], self.ports, protocol='udp')

    def __verifyFlow(self, spsession, exp_tn=''):
        if exp_tn == '':
            exp_tn = self.exp_ret
        self.step.genStep('Verify traffic goes out via tunnel: %s' % exp_tn)
        # Sleep 30 seconds for the flow to change status from pass-through to tunnel a2b/a2c.
        self.step.genInfo("Sleep 30 seconds waiting flow to change from pass-through to tunnel: %s" % exp_tn)
        time.sleep(30)
        # Verify flows
        assert_true(self.fCli.verifyFlowsCount(spsession, expected=1, loops=30, interval=10, ports=self.ports))
        self.step.genInfo('Matched flows: %s' % self.fCli.flows)
        return self.fCli.flows['Flows'][0]['tunnel']

    def test_ConfigureVrrpBetweenApplianceAndRouter(self):
        # Enable subnet sharing
        for sess in self.spsessions:
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')
        # Config Tunnels
        self.__configTunnels()
        # Config VRRP
        self.__configVRRP()
        # Remove Route Policies
        for sess in self.spsessions:
            deleteRoutePolicies(sess)
        # Erase network memory
        self.__systemNetworkMemoryErase()
        # Send Traffic
        self.__sendFlow()
        # Verify Traffic goes out the master tunnel
        exp_tn_1 = self.__verifyFlow(self.spsessions[0], '')
        assert_true(exp_tn_1 in self.exp_ret)
        # Shutdown/Reboot the master appliance
        sp_to_shut = 2 if exp_tn_1 == self.exp_ret[1] else 1
        exp_tn = self.exp_ret[0] if exp_tn_1 == self.exp_ret[1] else self.exp_ret[1]
        self.step.genStep('Shutdown/Reboot the appliance %s' % self.sp_names[sp_to_shut])
        self.spsessions[sp_to_shut].execute("write memory")
        self.spsessions[sp_to_shut].execute('reboot')
        self.spsessions[sp_to_shut].close()
        # Sleep 15 seconds
        self.step.genInfo("Sleep 15 seconds.")
        time.sleep(15)
        # Verify Traffic(only icmp or udp will but not tcp) switch to slave tunnel
        exp_tn_2 = self.__verifyFlow(self.spsessions[0], exp_tn)
        assert_true(exp_tn_2 in self.exp_ret)
        assert_true(exp_tn_2 != exp_tn_1)
        # Abort Traffic
        self.step.genStep('Abort udp traffic')
        abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])
        self.step.genInfo("Sleep 120 seconds waiting for appliance %s come back online" % self.sp_names[sp_to_shut])
        time.sleep(120)
        # Regain spb session otherwise teardown will have Exception: [Errno 9] Bad file descriptor
        self.step.genStep('regain spb session otherwise teardown will have Exception: [Errno 9] Bad file descriptor')
        self.spsessions[sp_to_shut] = ApplianceSession(self.sps[sp_to_shut])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Abort udp traffic')
            abortSendTrafficsByIperf(self.tgs[2], self.tgs[1])

            clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)

            # Restore VRRP config on spb and spc
            for sp in range(1,3):
                self.__deleteVRRP(sp)
                self.step.genStep("Restore VRRP config on %s" % self.sp_names[sp])
                cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'vrrp' in x]
                list(map(lambda x: self.spsessions[sp].execute(x), cmds))

            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
