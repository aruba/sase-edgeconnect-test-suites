import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyIfmgrCrashesWhenPPPoEWithWrongCredentialsIsRemoved
]
class TestVerifyIfmgrCrashesWhenPPPoEWithWrongCredentialsIsRemoved(TestCase):
    """
    VXOA-27887 - ifmgr crashes when a pppoe interface with wrong credentials is removed

    author: jhuang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        # ECV
        self.sp_name = ['autop-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        # VRs
        self.vrs_name = ['autop-rtrB1']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr5'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxb_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # Set another different password as PPPoE wrong credentials
        self.pppoe_pwd_wrong = lab_credentials.get('lab_password') + 'WC'

    def test_VerifyIfmgrCrashesWhenPPPoEWithWrongCredentialsIsRemoved(self):
        self.step.genStep("Remove wan0,wan1 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')

        self.step.genStep("Config PPPoE %s on VR: %s" % (self.pppoe_name, self.vrs_name[0]))
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        test_cnt = list(range(1, 3))
        for test_loop in test_cnt:
            self.step.genStep("Test loop: %s/%s" % (test_loop, len(test_cnt)))

            self.__addPPPoEWithWrongPwd()
            self.__recommendWaitTime(90)

            self.step.genStep("It tries to create a PPPoE interface but fails")

            self.step.genStep("Get PPPoE %s state and ip address" % self.pppoe_name)
            # Use execute_async instead of execute because sometime it will take much time waiting for return
            #self.spsessions[0].execute(" ")
            self.spsessions[0].execute_async('show interfaces virtual')
            while True:
                output = self.spsessions[0].execute_completed()
                if output:
                    break
                time.sleep(1)
            self.step.genStep("Check cli 'show interfaces virtual' response: %s" % output)
            ppp_state = 'DOWN'
            ppp_ip = '0.0.0.0'
            pstate = re.findall(r'state:\s*(\w+)', output, re.M)
            if len(pstate) > 0:
                ppp_state = pstate[0]
            ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
            if len(ips) > 0:
                ppp_ip = ips[0]
            self.step.genStep("Verify PPPoE %s state is: %s, ip address: %s" % (self.pppoe_name, ppp_state, ppp_ip))
            assert_true(ppp_state == 'DOWN' and ppp_ip == '0.0.0.0')

            self.step.genStep("Verify cli 'show interface %s' response" % self.pppoe_name)
            ret = self.spsessions[0].execute('show interfaces %s' % self.pppoe_name, timeout=60)
            assert_true("Unknown interface %s" % self.pppoe_name in ret)

            self.__removePPPoE()
            self.__recommendWaitTime()

            self.step.genStep("Verify cli 'show interface virtual' return nothing")
            output = self.spsessions[0].execute("show interfaces virtual", timeout=60)
            self.step.genInfo("'show interfaces virtual' response: %s" % output)
            assert_true(output.strip() == '' or output.strip() == 'show interfaces virtual')

    def __addPPPoEWithWrongPwd(self):
        self.step.genStep("Config PPPoE %s with wrong password(%s)" % (self.pppoe_name, self.pppoe_pwd_wrong))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd_wrong)
        cmd_z = 'etherdev %s' % self.pppoe_if
        self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z))

    def __removePPPoE(self):
        self.step.genStep("Delete PPPoE %s from appliance %s" % (self.pppoe_name, self.sp_name[0]))
        self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
        self.spsessions[0].execute('wr m', timeout=90)
        time.sleep(10)

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmds = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x, timeout=60), cmds))
        time.sleep(30)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.__removePPPoE()

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
