import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re, time


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyApplianceNotCrashAfterAddAndRemoveMultiplePPPoE
]
class TestVerifyApplianceNotCrashAfterAddAndRemoveMultiplePPPoE(TestCase):
    """
    VXOA-27946 - Add and remove multiple pppoe interfaces on appliance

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
        self.pppoe_if = 'wan0'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxa_wan0]
        ]
        self.pppoe_init = [
            # ['id', 'name', 'rtr']
            [0, 'ppp0', 'rtr5'],
            [1, 'ppp1', 'rtr6'],
            [2, 'ppp2', 'rtr7'],
            [3, 'ppp3', 'rtr8'],
            [4, 'ppp4', 'rtr9'],
            [5, 'ppp5', 'rtr10'],
            [6, 'ppp6', 'rtr11'],
            [7, 'ppp7', 'rtr12'],
            [8, 'ppp8', 'rtr13'],
            [9, 'ppp9', 'rtr14']
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1

    def test_VerifyApplianceNotCrashAfterAddAndRemoveMultiplePPPoE(self):
        self.step.genStep("Config PPPoE on VR: %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr2')

        test_cnt = list(range(1, 3))
        for test_loop in test_cnt:
            self.step.genStep("Test loop: %s/%s" % (test_loop, len(test_cnt)))
            self.__createPPPoE()
            self.__verifyPPPoEIsUp()
            self.__addPPPoEToDeployment()
            self.__removePPPoE()
            self.__verifyIPCPAcquiringAddress()
            self.__deletePPPoEFromDeployment()
            self.__recommendWaitTime()
            self.__rebootAppliance(0)

    def __createPPPoE(self):
        self.step.genStep("Create 9 interfaces (ppp0 to ppp9) on wan0")
        # cmd_u = 'username %s password %s' % (self.pppoe_usr, self.pppoe_pwd)
        # cmd_e = 'etherdev %s' % self.pppoe_if
        # for pppoe in self.pppoe_init:
        #     self.step.genInfo("Create PPPoE %s" % pppoe[1])
        #     cmd_i = 'interface %s virtual pppoe' % pppoe[1]
        #     self.spsessions[0].execute('%s %s %s' % (cmd_i, cmd_u, cmd_e), timeout=90)
        #     self.spsessions[0].execute('wr m')
        #     self.__recommendWaitTime()
        pppoe_data = {}
        for pppoe in self.pppoe_init:
            pppoe_data[str(pppoe[1])] = {
                "DNS2":"0.0.0.0",
                "DNS1":"0.0.0.0",
                "DEFAULTROUTE":False,
                "PING":0,
                "CLAMPMSS":1412,
                "DEMAND":False,
                "CONNECT_POLL":2,
                "UNIT":pppoe[0],
                "ACNAME":"",
                "PPPOE_TIMEOUT":80,
                "LINUX_PLUGIN":"/etc/ppp/plugins/rp-pppoe.so",
                "ETH":"wan0",
                "CONNECT_TIMEOUT":30,
                "DNSTYPE":"NOCHANGE",
                "RETRY_ON_FAILURE":True,
                "FIREWALL":0,
                "PPPD_EXTRA":"",
                "PEERDNS":False,
                "PPPOE_EXTRA":"",
                "SERVICENAME":"",
                "SYNCHRONOUS":False,
                "USERNAME":"%s" % self.pppoe_usr,
                "PASSWORD":"%s" % self.pppoe_pwd,
                "self":"%s" % pppoe[1],
                "LCP-INTERVAL":20,
                "LCP-FAILURE":3
            }
        self.step.genInfo("pppoe_data: %s" % pppoe_data)
        ret = appliancePostBySp(RestURL.PPPOE_CONFIG, pppoe_data, self.sps[0])
        self.step.genInfo("Add PPPoE ret: %s" % ret)
        self.__recommendWaitTime(100)

    def __addPPPoEToDeployment(self):
        for pppoe in self.pppoe_init:
            self.step.genInfo("Add PPPoE %s to the Deployment page" % pppoe[1])
            self.spsessions[0].execute('system router %s create interface %s wan' % (pppoe[2], pppoe[1]))
            self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (pppoe[2], pppoe[0]))
            self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (pppoe[2], pppoe[0]))
            self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (pppoe[2], pppoe[0]))
            time.sleep(2)
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def __removePPPoE(self):
        self.step.genStep("Remove all PPPoE interfaces from PPPoE Configuration page")
        for pppoe in self.pppoe_init:
            self.step.genInfo("Remove PPPoE %s" % pppoe[1])
            # self.spsessions[0].execute('no interface %s virtual pppoe' % pppoe[1], timeout=90)
            # self.spsessions[0].execute('wr m', timeout=90)
            # time.sleep(15)
            ret = applianceRestDeleteBySp(RestURL.PPPOE_DELETE % pppoe[1], self.sps[0])
            self.step.genInfo("Remove PPPoE ret: %s" % ret)
            time.sleep(15)
        self.__recommendWaitTime()

    def __deletePPPoEFromDeployment(self):
        self.step.genStep("Delete all PPPoE interfaces from Deployment page")
        for pppoe in self.pppoe_init:
            self.step.genInfo("Delete PPPoE %s" % pppoe[1])
            self.spsessions[0].execute('no system router %s' % pppoe[2])
            time.sleep(2)
        self.spsessions[0].execute('wr m')
        self.step.genStep("Sleep 30 seconds")
        time.sleep(30)

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

    def __verifyPPPoEIsUp(self):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 10):
            output = self.spsessions[0].execute('show interfaces virtual', timeout=60)
            state_up = output.count('UP')
            self.step.genInfo("Loop: %d, state UP count: %d" % (num + 1, state_up))
            if state_up == len(self.pppoe_init):
                self.step.genStep("All the pppoe interfaces should get IP address")
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interfaces IPs: %s" % ips)
        if len(ips) == len(self.pppoe_init) and '0.0.0.0' not in ips:
            self.reboot_required = 0
        assert_equal(self.reboot_required, 0)

    def __verifyIPCPAcquiringAddress(self):
        self.step.genStep("Get the current deployment configuration by REST API")
        modeIfs = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])['modeIfs']
        self.step.genInfo("modeIfs: %s" % str(modeIfs))
        ipcp_cnt = 0
        ppp_names = []
        for num, pppoe in enumerate(self.pppoe_init):
            ppp_names.append(pppoe[1])
        self.step.genInfo("ppp_names: %s" % ppp_names)
        for num, interface in enumerate(modeIfs):
            if interface['ifName'] in ppp_names:
                self.step.genInfo("matched: %s" % str(interface))
                if interface['applianceIPs'][0]['ip'] == '0.0.0.0':
                    ipcp_cnt += 1
        self.step.genStep("Make sure all the IP addresses are removed.")
        assert_true(ipcp_cnt >= 1)

    def __rebootAppliance(self, sp=0):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m', timeout=60)
        self.spsessions[sp].execute('reboot', timeout=90)
        time.sleep(5)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 90 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(90)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 15))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove PPPoE")
            self.__removePPPoE()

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