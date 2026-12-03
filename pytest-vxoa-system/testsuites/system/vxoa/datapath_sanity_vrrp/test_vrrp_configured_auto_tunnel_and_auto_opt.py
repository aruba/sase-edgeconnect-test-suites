import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.cli.flowscli import FlowsCli

pytestmark = [
    pytest.mark.datapath_sanity_vrrp,
    pytest.mark.TestVrrpConfigureAutoTunnelAndAutoOpt,
    pytest.mark.skip()
]
class TestVrrpConfigureAutoTunnelAndAutoOpt(FlowsCli, TestCase):
    """
    ***** Disabling this testcase for 9.0 because of VXOA-52792 ****
    vxoa-3632:VRRP - Configured auto-tunnel & auto-opt
    Configured auto-tunnel & auto-opt;
    run traffic through appliance(s) and verify tunnel(s) are formed and traffic is optimized.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrrp_wan = self.tb_para['VRRP_W']
        self.vrrp_lan = self.tb_para['VRRP_L']
        self.vrrp = [
            # [Group ID, Interface, Virtual IP, Priority, Appliance]
            [10, 'wan0', self.vrrp_wan, 130, 2],
            [11, 'lan0', self.vrrp_lan, 130, 2],
            [10, 'wan0', self.vrrp_wan, 128, 3],
            [11, 'lan0', self.vrrp_lan, 128, 3]
        ]
        # SPs
        self.sp_names = ['offshore3-vxa', 'offshore3-vxa2', 'offshore3-vxb', 'offshore3-vxb2']
        self.sps = []
        for name in self.sp_names:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # TGs
        self.tg_names = ['offshore3-tga', 'offshore3-tgb']
        self.tgs = createSpecificTgInfos(self.tg_names, 'full')
        # Flow helper
        self.flowscli = FlowsCli()
        self.other_app = 'no'
        self.ports = ["2153"]

    def test_VrrpConfigureAutoTunnelAndAutoOpt(self):
        # Config WCCP and advertise tga subnet on spa
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Remove all exist Route Policies on %s." % self.sp_names[num])
            deleteRoutePolicies(sess)

            self.step.genStep("Remove all exist Qos Policies on %s." % self.sp_names[num])
            deleteQoSPolicies(sess)

            self.step.genStep("Remove all exist Opt Policies on %s." % self.sp_names[num])
            deleteOptPolicies(sess)

            self.step.genStep("Remove all exist Tunnels on %s." % self.sp_names[num])
            deleteTunnel([sess])

            self.step.genStep("Enable 'Automatically establish tunnels' and 'Use shared subnet information'")
            configSubnetsSharing(sess, status="enable")
            configLocalSubnetsSharing(sess, status="enable", side='both')

            self.step.genStep("Enable system auto-tunnel on %s" % self.sp_names[num])
            sess.execute("system auto-ipid enable")
            sess.execute("system auto-syn enable")
            sess.execute("system auto-tunnel enable")

            self.step.genStep("Use the system network-memory command to erase system network memory.")
            sess.execute("system network-memory erase")
            time.sleep(5)

            self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[num])
            output = sess.execute('show vrrp brief')
            lines = output.split("\r\n")
            lines_count = len(lines)
            for j in range(lines_count):
                row = lines[j].strip().split()
                if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                    sess.execute('no interface %s vrrp %s' % (row[0], row[1]))

            if num > 0:
                self.step.genStep('Add new VRRP configuration on %s.' % self.sp_names[num])
                for rp in self.vrrp:
                    if rp[-1] == num:
                        sess.execute('interface %s vrrp %s ip %s' % (rp[1], rp[0], rp[2]))
                        sess.execute('interface %s vrrp %s priority %s' % (rp[1], rp[0], rp[3]))
                        sess.execute('interface %s vrrp %s admin up' % (rp[1], rp[0]))
                sess.execute('show vrrp brief')

        self.step.genStep('Check ip route on %s.' % self.tg_names[1])
        ret = self.tgs[1]["tgsess"].execute('ip route | grep default')
        if ret == '' or ('default via ' + lab_credentials.get('ip_1103') + ' dev eth1') not in ret:
            self.step.genStep('Reboot eth0/eth1')
            self.tgs[1]["tgsess"].execute('ifup eth1')
            self.tgs[1]["tgsess"].execute(('ip route add default via ' + lab_credentials.get('ip_1103') + ' dev eth1'))

        self.step.genStep('Send traffic from tga to tgb with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.ports)

        self.step.genStep("Sleep 20 seconds.")
        time.sleep(20)

        self.step.genStep('Abort tcp traffic')
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])

        self.step.genStep("Sleep 30 seconds.")
        time.sleep(30)

        self.step.genStep('Resend traffic from tga to tgb with tcpperf')
        sendTrafficsOnPortsByTcpPerf(self.tgs[1], self.tgs[0], self.ports)

        self.step.genStep("Verify tunnel(s) are formed and traffic is optimized on offshore3-vxa2/offshore3-vxb.")
        ret = self.flowscli.verifyFlowsCount(spsession=self.spsessions[2],
                                             expected=1,
                                             ports=self.ports,
                                             src_ip=self.tgs[0]['datapath_ip'],
                                             dst_ip=self.tgs[1]['datapath_ip']
                                             )
        assert_true(ret)
        self.step.genInfo('Matched flows: %s' % self.flowscli.flows)
        assert_true('auto_tun_' in self.flowscli.flows['Flows'][0]['tunnel'])

        self.step.genStep('Abort tcp traffic')
        abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            abortSendTrafficsByTcpPerf(self.tgs[1], self.tgs[0])
            clearAllTgInfos(self.tgs)
            resetTunnel(self.spsessions, self.sps)

            # Restore VRRP config on spb and spc
            for sp in range(1,3):
                self.step.genStep('Delete all existing VRRP configuration on %s.' % self.sp_names[sp])
                output = self.spsessions[sp].execute('show vrrp brief')
                lines = output.split("\r\n")
                lines_count = len(lines)
                for j in range(lines_count):
                    row = lines[j].strip().split()
                    if row[0] != "show" and row[0] != "Intf" and row[0] != "%":
                        self.spsessions[sp].execute('no interface %s vrrp %s' % (row[0], row[1]))
                self.step.genStep("Restore VRRP config on %s" % self.sp_names[sp])
                cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'vrrp' in x]
                list(map(lambda x: self.spsessions[sp].execute(x), cmds))

            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)