import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestCreatePassthroughTunnelsOnPPPoEInterfaces
]
class TestCreatePassthroughTunnelsOnPPPoEInterfaces(FlowsHelpers, TestCase):
    """
    vxoa-4581:Create Passthrough tunnels on PPPoE interfaces

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa', 'autop-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrB1', 'autop-rtrB2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']
        # PPPoE settings
        self.pppoe_usr = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0],
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan1]
        ]
        self.pppoe_init = [
            # ['appliance', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [1, 0, 'ppp0', 'wan0', 'rtr5', self.pppoe_usr, self.pppoe_pwd],
            [1, 1, 'ppp1', 'wan1', 'rtr6', self.pppoe_usr, self.pppoe_pwd]
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1

    def test_CreatePassthroughTunnelsOnPPPoEInterfaces(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Config PPPoE on %s" % name)
            configVRPPPoE(self.vrs[num]['vr_sess'], self.pppoe_config[num], self.pppoe_auth)

        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            self.step.genStep("Config PPPoE %s on %s on %s" % (pppoe[2], pppoe[3], self.sp_name[sp]))
            cmd_x = 'interface %s virtual pppoe' % pppoe[2]
            cmd_y = '%s username %s password %s etherdev %s' % (cmd_x,pppoe[5],pppoe[6],pppoe[3])
            # DO NOT RUN below line or it will cause the pre virtual pppoe FAIL to get ip addresss.
            #self.spsessions[sp].execute('no %s' % cmd_x)
            self.spsessions[sp].execute(cmd_y, timeout=90)
            time.sleep(10)
            self.step.genStep("Add a pppoe interface %s to the deployment page on %s" % (pppoe[2],self.sp_name[sp]))
            self.spsessions[sp].execute('no system router %s' % pppoe[4])
            self.spsessions[sp].execute('system router %s create interface %s wan' % (pppoe[4], pppoe[2]))
            self.spsessions[sp].execute('system router %s pppoe %s inbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s outbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s security-mode 0' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('wr m', timeout=90)
            time.sleep(10)

        self.step.genStep("Remove wan0 wan1/lan1 from %s" % self.sp_name[1])
        list(map(lambda x: self.spsessions[1].execute('no system router rtr%s' % x), list(range(2, 5))))

        self.step.genStep("Sleep 60 seconds for getting ip address for PPPoE")
        time.sleep(60)

        self.pppoe_ips = self.__waitPPPoE(sp=1, exp_status='UP', exp_cnt=2, loops=10, interval=15)

        # for pppoe in self.pppoe_init:
        #     sp = pppoe[0]
        #     self.step.genStep("Verify PPPoE %s on %s" % (pppoe[2], self.sp_name[sp]))
        #     self.step.genStep("Check and get ip address of PPPoE interfaces ppp0 and ppp1")
        #     self.spsessions[sp].execute('')
        #     self.spsessions[sp].execute('')
        #     self.spsessions[sp].execute('')
        #     output = self.spsessions[sp].execute('sh interfaces %s' % pppoe[2], timeout=60)
        #     ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', output, re.M)
        #     if ip:
        #         self.pppoe_ips.append(ip[0])
        # self.step.genStep("Verify PPPoE interfaces ips: %s" % self.pppoe_ips)
        assert_equal(2, len(self.pppoe_ips))
        if len(self.pppoe_ips) == 2:
            self.reboot_required = 0

        # Tunnels
        self.tunnels = [
            # [Tunnel Alias, Local IP, Remote IP, Passthrough Tunnel Mode, Appliance]
            ['vxa_wan0_vxb_ppp0', self.vxa_wan0, self.pppoe_ips[0], 'no_encap', 0],
            ['vxa_wan0_vxb_ppp1', self.vxa_wan0, self.pppoe_ips[1], 'gre_ip', 0],
            ['vxb_ppp0_vxa_wan0', self.pppoe_ips[0], self.vxa_wan0, 'no_encap', 1],
            ['vxb_ppp1_vxa_wan0', self.pppoe_ips[1], self.vxa_wan0, 'gre_ip', 1]
        ]
        # verify tunnels
        self.exp_tn = [2, 2]

        self.step.genStep("Enable Subnet Sharing")
        self.__configSubnetSharing()

        self.step.genStep("Config Passthrough Tunnels")
        self.__configPassthroughTunnels()

    def __waitPPPoE(self, sp=1, exp_status='UP', exp_cnt=2, loops=10, interval=15):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        status_cnt = 0
        pppoe_ips = []
        for num in range(0, loops):
            output = self.spsessions[sp].execute('show interfaces virtual', timeout=60)
            status_cnt = output.count(exp_status)
            self.step.genInfo("Loop: %d, Status %s count: %d" % (num+1, exp_status, status_cnt))
            if status_cnt == exp_cnt:
                pppoe_ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                self.step.genInfo("Verify PPPoE interfaces ips: %s" % pppoe_ips)
                break
            else:
                self.step.genInfo("Sleep %d seconds and try again" % interval)
                time.sleep(interval)
            self.spsessions[sp].execute(' ')
            self.spsessions[sp].execute(' ')
        self.step.genStep("PPPoE Status: %s, Act count: %d, Exp count: %d," % (exp_status, status_cnt, exp_cnt))
        assert_equal(status_cnt, exp_cnt)
        return pppoe_ips

    def __configSubnetSharing(self, status='enable'):
        for sp, sess in enumerate(self.spsessions):
            self.step.genStep("%s 'Use shared subnet information' on %s" % (status, self.sp_name[sp]))
            configSubnetsSharing(sess, status)
            self.step.genStep("%s 'Automatically include local subnets' on %s" % (status, self.sp_name[sp]))
            configLocalSubnetsSharing(sess, status)

    def __configPassthroughTunnels(self):
        # Create tunnels
        self.step.genStep("Delete all exist tunnels")
        deleteTunnel(self.spsessions)
        for num,sess in enumerate(self.spsessions):
            self.step.genStep("Create tunnels on appliance %s." % self.sp_name[num])
            for tn in self.tunnels:
                if tn[-1] == num:
                    sess.execute("interface tunnel %s create %s %s 32 auto %s" % (tn[0], tn[1], tn[2], tn[3]))
                    sess.execute("interface tunnel %s admin up" % tn[0])
        # Verify tunnels are created and up/active
        self.verifyTunnelsUpCount(self.spsessions, 2, loops=30, interval=15, passthroughinclude=False)
        # for sp, sess in enumerate(self.spsessions):
        #     self.step.genStep("Check tunnels on appliance %s" % self.sp_name[sp])
        #     count = 0
        #     for j in range(10):
        #         response = sess.execute("show tunnel summary")
        #         count = response.count("Up - Active")
        #         self.step.genInfo("%s tunnels are created and up/active." % count)
        #         if count == self.exp_tn[sp]:
        #             break
        #         time.sleep(10)
        #     self.step.genInfo("Verify tunnels count %s is the same as expected: %s" % (self.exp_tn[sp], count))
        #     assert_equal(count, self.exp_tn[sp])

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m')
        self.spsessions[sp].execute('reboot')
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Reset tunnels.")
            resetTunnel(self.spsessions, self.sps)

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                self.spsessions[sp].execute('no system router %s' % pppoe[4])
                self.spsessions[sp].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                self.spsessions[sp].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(1)

            if self.reboot_required == 1:
                self.__rebootAppliance(1)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)