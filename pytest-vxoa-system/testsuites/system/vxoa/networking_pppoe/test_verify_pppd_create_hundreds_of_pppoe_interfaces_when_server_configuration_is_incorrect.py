import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
import lab_credentials
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyPPPDCreateHundredsPPPoEWhenServerConfigIncorrect
]
class TestVerifyPPPDCreateHundredsPPPoEWhenServerConfigIncorrect(TestCase):
    """
    VXOA-27890 - pppd goes in a loop to create hundreds of pppoe interfaces if the server configuration is incorrect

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
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0'
        self.pppoe_rtr = 'rtr5'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxa_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # behavior on <redacted-ip> and <redacted-ip>+ are different
        self.beyond_8151 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0311')))

    def test_VerifyPPPDCreateHundredsPPPoEWhenServerConfigIncorrect(self):
        self.step.genStep("Remove wan0,wan1 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr2')

        self.step.genStep("Config PPPoE %s on VR: %s" % (self.pppoe_name, self.vrs_name[0]))
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.__modifyVirtualTemplate(self.vrs[0]['vr_sess'], ip_unnumbered='disable')
        self.__addPPPoE()

        self.step.genStep("The interface status will be down and it will not have IP address.")
        self.step.genStep("Get PPPoE %s state and ip address" % self.pppoe_name)
        self.__verifyPPPoE(0, 'no')

        self.step.genStep(("On " + lab_credentials.get('ip_0310') + " will go in a loop to create many pppoe interfaces with status down."))
        self.step.genStep(("On " + lab_credentials.get('ip_0311') + " only one interface will be present on the appliance."))

        self.step.genStep("Now change back the Cisco router configuration to normal.")
        self.__modifyVirtualTemplate(self.vrs[0]['vr_sess'], ip_unnumbered='enable')
        self.__recommendWaitTime(200)

        self.step.genStep("Do not make any changes on appliance, Check the pppoe interface should get an IP address")
        self.__verifyPPPoE(0, 'no')
        # Fixed in VXOA-51263 since private image VXOA <redacted-ip>_77230p;
        # self.__verifyPPPoE(1, 'yes')

    def __modifyVirtualTemplate(self, vr_session, ip_unnumbered='disable'):
        vt_mod = "ip unnumbered GigabitEthernet %s" % self.pppoe_config[0][4]
        if ip_unnumbered == 'disable':
            vt_mod = "no %s" % vt_mod
        self.step.genStep("Make the following changes on VR %s: %s" % (self.vrs_name[0], vt_mod))
        vr_session.execute("")
        vr_session.execute("conf t")
        vr_session.execute("interface Virtual-Template %s" % self.pppoe_config[0][3])
        vr_session.execute("mtu 1492")
        vr_session.execute("%s" % vt_mod)
        vr_session.execute("peer default ip address pool %s" % self.pppoe_config[0][5])
        vr_session.execute("ppp authentication pap")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(5)
        rets = vr_session.execute("sh run | s interface Virtual-Template")
        self.step.genInfo("\r\n" + rets)

    def __addPPPoE(self, wait=90):
        self.step.genStep("Config PPPoE %s on appliance %s" % (self.pppoe_name, self.sp_name[0]))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        time.sleep(10)
        self.spsessions[0].execute('wr m', timeout=90)
        self.__recommendWaitTime(wait)

    def __removePPPoE(self, wait=90):
        for num in range(0, 2):
            self.step.genStep("Delete PPPoE(%s) from appliance %s" % (num, self.sp_name[0]))
            self.spsessions[0].execute('no interface ppp%s virtual pppoe' % num, timeout=90)
            time.sleep(15)
        self.spsessions[0].execute('wr m', timeout=90)
        self.__recommendWaitTime(wait)

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

    def __verifyPPPoE(self, ppp_id=0, exp_state='no'):
        cmd = 'show interfaces ppp%d' % ppp_id
        for num in range(1, 11):
            self.step.genStep("[%s/10] Check pppoe interface ppp%d state and ip address" % (num, ppp_id))
            output = self.spsessions[0].execute(cmd, timeout=60)
            if 'Unknown interface' in output:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
            else:
                break
        ppp_up = re.findall(r'Link up:\s*?(\w+)', output)[0]
        ppp_ip = re.findall("IP address.*?([0-9.]+)", output)
        self.step.genStep("PPPoE: %d, Link UP: %s, Expected: %s, IP: %s" % (ppp_id, ppp_up, exp_state, ppp_ip))
        assert_true((exp_state == 'no' and len(ppp_ip) == 0) or (exp_state == 'yes' and len(ppp_ip) == 1))

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 7))))
        cmd_s = [x for x in self.sps[sp]['init_script'].split('\r\n') if 'system router' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmd_s))

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m', timeout=60)
        self.spsessions[sp].execute('reboot', timeout=60)
        time.sleep(10)
        self.step.genStep("Waiting about 60 seconds for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 45 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(45)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.__removePPPoE(30)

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