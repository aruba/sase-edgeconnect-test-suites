import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyIfmgrFailsToRestartPPPoEAfterLinkOutage
]
class TestVerifyIfmgrFailsToRestartPPPoEAfterLinkOutage(TestCase):
    """
    VXOA-28146: ifmgr fails to restart PPPoE interface after a link outage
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
        self.vrs_name = ['autop-rtrB1', 'autop-rtrB2']
        self.vrs = createSpecificVRInfo(self.vrs_name)
        # Testbed Params
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxb_wan0 = self.tb_params['vxb-wan0-ip']
        self.vxb_wan1 = self.tb_params['vxb-wan1-ip']
        # PPPoE settings
        self.pppoe_usr = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # ['user', 'pwd', 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_usr, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxb_wan0],
            [self.pppoe_usr, self.pppoe_pwd, 'global', 1, 2, 'pool1', self.vxb_wan1]
        ]
        self.pppoe_init = [
            # ['VR', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [0, 0, 'ppp0', 'wan0', 'rtr5', self.pppoe_usr, self.pppoe_pwd],
            [1, 1, 'ppp1', 'wan1', 'rtr6', self.pppoe_usr, self.pppoe_pwd]
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1
        # On Cisco router flap the interface
        self.interface_flap = ['', 'shutdown', 'no_shutdown']
        # Skip to check errors in messages log file when case involved with appliance reboot
        self.skip_errors = True

    def __configVRInterfaceFlap(self, vr_session, gigabit_eth=2, int_flap=''):
        self.step.genStep("On Cisco router flap(%s) the interface GigabitEthernet %s" % (int_flap, gigabit_eth))
        vr_session.execute("")
        vr_session.execute("conf t")
        vr_session.execute("interface GigabitEthernet %s" % gigabit_eth)
        if int_flap == 'shutdown':
            vr_session.execute("shutdown")
        else:
            vr_session.execute("no shutdown")
        vr_session.execute("end")
        vr_session.execute("write mem")
        time.sleep(15)
        ret = vr_session.execute("sh run int g2")
        self.step.genInfo(ret)

    def test_VerifyIfmgrFailsToRestartPPPoEAfterLinkOutage(self):
        for pppoe in self.pppoe_init:
            vr_id = pppoe[0]
            ppp_id = pppoe[1]
            ppp_name = pppoe[2]
            ppp_wan = pppoe[3]
            ppp_rtr = pppoe[4]
            ppp_usr = pppoe[5]
            ppp_pwd = pppoe[6]
            vr_name = self.vrs_name[vr_id]
            vr_sess = self.vrs[int(vr_id)]['vr_sess']
            self.step.genStep("Test PPPoE: %s" % ppp_name)

            self.__removePPPoE(0, ppp_rtr, ppp_name)

            self.step.genStep("Config PPPoE on VR(%s)" % vr_name)
            configVRPPPoE(vr_sess, self.pppoe_config[ppp_id], self.pppoe_auth)

            self.step.genStep("Config PPPoE %s on %s" % (ppp_name, ppp_wan))
            cmd_x = 'interface %s virtual pppoe' % ppp_name
            cmd_y = 'username %s password %s etherdev %s' % (ppp_usr, ppp_pwd, ppp_wan)
            self.spsessions[0].execute('%s %s' % (cmd_x, cmd_y), timeout=90)

            self.step.genStep("Sleep 30 senconds")
            time.sleep(20)

            if ppp_wan == 'wan0':
                self.step.genStep("Remove wan0from %s" % self.sp_name[0])
                self.spsessions[0].execute('no system router rtr3', timeout=90)
            elif ppp_wan == 'wan1':
                self.step.genStep("Remove wan1 from %s" % self.sp_name[0])
                self.spsessions[0].execute('no system router rtr4', timeout=90)

            self.step.genStep("Sleep 30 senconds")
            time.sleep(30)

            self.step.genStep("Add pppoe interface %s to the deployment page" % ppp_name)
            self.spsessions[0].execute('system router %s create interface %s wan' % (ppp_rtr, ppp_name))
            self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (ppp_rtr, ppp_id))
            self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (ppp_rtr, ppp_id))
            self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (ppp_rtr, ppp_id))

            self.__recommendWaitTime()
            self.__verifyPPPoE('', ppp_id)

            self.__configVRInterfaceFlap(vr_sess, 2, 'shutdown')
            self.__recommendWaitTime()
            self.__verifyPPPoE('shutdown', ppp_id)

            self.__configVRInterfaceFlap(vr_sess, 2, 'no_shutdown')
            self.__recommendWaitTime()
            self.__verifyPPPoE('no_shutdown', ppp_id)

        # Set reboot required flag for teardown
        self.reboot_required = 0

    def __verifyPPPoE(self, int_flap='', ppp_id=0):
        if int_flap == 'shutdown':
            self.step.genInfo("After shutting the interface GigabitEthernet2")
            self.step.genInfo("the ppp%s interface will be automatically removed" % ppp_id)
            output = ''
            cmd = 'sh interfaces ppp%s' % ppp_id
            for num in range(1, 10):
                self.step.genInfo("Loop: %d/10, cli: %s" % (num, cmd))
                output = self.spsessions[0].execute(cmd, timeout=120)
                if 'Unknown interface' in output:
                    break
                else:
                    time.sleep(20)
            assert_true('Unknown interface' in output)
        else:
            output = ''
            cmd = 'sh interfaces ppp%s' % ppp_id
            for num in range(1, 10):
                self.step.genInfo("Loop: %d/10, cli: %s" % (num, cmd))
                output = self.spsessions[0].execute(cmd, timeout=120)
                if 'Unknown interface' not in output and 'IP address' in output:
                    break
                else:
                    time.sleep(20)
            if 'IP address' in output or 'IPv4 address' in output:
                link_up = re.findall(r'Link up:\s*?(\w+)', output, re.M)[0]
                link_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', output, re.M)[0]
                self.step.genInfo("Link up: %s, IP address: %s" % (link_up, link_ip))
                assert_true(link_ip != ('0.0.0.0') and link_up.lower() == 'yes')
                if ppp_id == 0:
                    self.step.genInfo(("ppp0 should be the same as wan0 on subnet " + lab_credentials.get('ip_1176') + "/24"))
                else:
                    self.step.genInfo(("ppp1 should be the same as wan1 on subnet " + lab_credentials.get('ip_1179') + "/24"))
                assert_equal(link_ip[:9], self.pppoe_config[int(ppp_id)][-1][:9])
            else:
                self.step.genWarning("ifmgr fails to restart PPPoE interface after a link outage")
                assert_true('IP address' in output or 'IPv4 address' in output)

    def __removePPPoE(self, sp=0, ppp_rtr='rtr5', ppp_name='ppp0'):
        self.step.genStep("Remove PPPoE(%s) from Deployment" % ppp_name)
        self.spsessions[sp].execute('no system router %s' % ppp_rtr, timeout=120)
        time.sleep(15)
        self.step.genStep("Remove PPPoE(%s) from PPPoE" % ppp_name)
        self.spsessions[sp].execute('no interface %s virtual pppoe' % ppp_name, timeout=120)
        self.spsessions[sp].execute('wr m', timeout=90)
        time.sleep(15)

    def __recommendWaitTime(self, wait=120):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait %s seconds while adding and removing PPPoE interfaces" % wait)
        time.sleep(wait)

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('write memory')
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
            self.__configVRInterfaceFlap(self.vrs[0]['vr_sess'], 2, 'no_shutdown')

            self.step.genStep('Close VRs.')
            clearAllVRInfo(self.vrs)

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                self.__removePPPoE(0, pppoe[4], pppoe[2])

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
