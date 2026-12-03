import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestTunneldCrashedAfterDeletingAPPPoEInterface
]
class TestTunneldCrashedAfterDeletingAPPPoEInterface(TestCase):
    """
    VXOA-26054 - Tunneld crashed after deleting a PPPoE interface

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxa']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrA']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        # PPPoE settings
        self.pppoe_usr = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxa_wan0]
        ]
        self.pppoe_init = [
            # ['appliance', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [0, 0, 'ppp0', 'wan0', 'rtr3', self.pppoe_usr, self.pppoe_pwd],
            [0, 1, 'ppp1', 'wan0', 'rtr4', self.pppoe_usr, self.pppoe_pwd]
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # vxoa version
        self.sp_version = getApplianceVersion(self.spsessions[0], 'first_3d_int')

    def test_TunneldCrashedAfterDeletingAPPPoEInterface(self):
        self.step.genStep("Config PPPoE on %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr2')

        # Repeat the steps above for 3 times
        test_cnt = list(range(1, 4))
        for test_loop in test_cnt:
            self.step.genStep("Loop: %d/%d" % (test_loop, len(test_cnt)))

            self.step.genStep("Create pppoe interface ppp0 on wan0 and ppp1 on wan0")
            for i, pppoe in enumerate(self.pppoe_init):
                sp = pppoe[0]
                sess = self.spsessions[sp]
                cmd_x = 'interface %s virtual pppoe' % pppoe[2]
                cmd_y = 'username %s password %s' % (pppoe[5], pppoe[6])
                cmd_z = 'etherdev %s' % pppoe[3]
                self.step.genStep("Config PPPoE %s on %s on %s" % (pppoe[2], pppoe[3], self.sp_name[sp]))
                sess.execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
                self.step.genInfo("Sleep 90 seconds")
                time.sleep(90)

            self.step.genStep("Add both the interfaces in deployment page")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                self.step.genStep("Add a pppoe %s to the deployment page on %s" % (pppoe[2],self.sp_name[sp]))
                self.spsessions[sp].execute('no system router %s' % pppoe[4])
                self.spsessions[sp].execute('system router %s create interface %s wan' % (pppoe[4], pppoe[2]))
                self.spsessions[sp].execute('system router %s pppoe %s inbound-max-bw 2000' % (pppoe[4], pppoe[1]))
                self.spsessions[sp].execute('system router %s pppoe %s outbound-max-bw 2000' % (pppoe[4], pppoe[1]))
                self.spsessions[sp].execute('system router %s pppoe %s security-mode 0' % (pppoe[4], pppoe[1]))
                self.step.genInfo("Sleep 10 seconds")
                time.sleep(10)

            self.step.genStep("Get PPPoE interface ppp0 and ppp1 IP address")
            self.pppoe_ips = []
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                sess = self.spsessions[sp]
                self.step.genStep("Get IP address for interface %s" % pppoe[2])
                for num in range(0, 10):
                    ret = sess.execute('show interfaces %s' % pppoe[2], timeout=60)
                    pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret, re.M)[0]
                    self.step.genInfo("Loop: %d, PPPoE: %s, IP: %s" % (num+1, pppoe[2], pppoe_ip))
                    if pppoe_ip != '0.0.0.0':
                        self.pppoe_ips.append(pppoe_ip)
                        break
                    else:
                        self.step.genInfo("Sleep 30 seconds and try again")
                        time.sleep(30)
            if len(self.pppoe_ips) == len(self.pppoe_init):
                self.reboot_required = 0
            else:
                self.reboot_required = 1
            self.step.genStep("Verify PPPoE interfaces IPs: %s" % self.pppoe_ips)
            assert_equal(len(self.pppoe_ips), len(self.pppoe_init))

            self.step.genStep("Remove pppoe interface ppp0 and ppp1")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                sess = self.spsessions[sp]
                sess.execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                sess.execute('wr m', timeout=90)
                self.step.genInfo("Sleep 90 seconds")
                time.sleep(90)

            self.step.genStep("The Deployment page will show IPCP acquiring address for ppp0 and ppp1 interface")
            self.__verifyIPCPAcquiringAddress()

            self.step.genStep("Wait 15 seconds")
            time.sleep(15)

            self.step.genStep("Verify appliance should not crash")
            ret = self.spsessions[0].execute('sh clock')
            assert_true(ret != '')

    def __verifyIPCPAcquiringAddress(self):
        self.step.genStep("Get the current deployment configuration by REST API")
        modeIfs = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])['modeIfs']
        self.step.genInfo("modeIfs: %s" % str(modeIfs))
        ipcp_state = 0
        for num, interface in enumerate(modeIfs):
            if interface['ifName'] == self.pppoe_init[0][2] or interface['ifName'] == self.pppoe_init[1][2]:
                self.step.genInfo("matched: %s" % str(interface))
                if interface['applianceIPs'][0]['ip'] == '0.0.0.0':
                    ipcp_state += 1
        assert_true(ipcp_state >= 1)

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
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 5))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                self.spsessions[sp].execute('no system router %s' % pppoe[4])
                self.spsessions[sp].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                self.spsessions[sp].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)