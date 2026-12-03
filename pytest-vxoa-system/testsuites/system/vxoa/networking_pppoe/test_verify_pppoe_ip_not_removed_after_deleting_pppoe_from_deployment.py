import pytest
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re
import lab_credentials


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_common,
    pytest.mark.TestVerifyPPPoEIPNotRemovedAfterDeletingPPPoEFromDeployment,
    pytest.mark.skip()
]
class TestVerifyPPPoEIPNotRemovedAfterDeletingPPPoEFromDeployment(TestCase):
    """
    VXOA-23814 - Deleting a PPPoE interface from deployment is removing ip address of ppp interface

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
        self.vrs_name = ['autop-rtrB1','autop-rtrB2']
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
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0],
            [self.pppoe_usr, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan1]
        ]
        self.pppoe_init = [
            # ['appliance', 'id', 'name', 'interface', 'rtr', 'user', 'pwd']
            [0, 0, 'ppp0', 'wan0', 'rtr5', self.pppoe_usr, self.pppoe_pwd],
            [0, 1, 'ppp1', 'wan1', 'rtr6', self.pppoe_usr, self.pppoe_pwd]
        ]
        # pppoe ips
        self.pppoe_ips = []
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1

    def test_VerifyPPPoEIPNotRemovedAfterDeletingPPPoEFromDeployment(self):
        for num, name in enumerate(self.vrs_name):
            self.step.genStep("Config PPPoE on %s" % name)
            configVRPPPoE(self.vrs[num]['vr_sess'], self.pppoe_config[num], self.pppoe_auth)

        self.step.genStep("Remove wan0,wan1 from %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router rtr3')
        self.spsessions[0].execute('no system router rtr4')
        self.spsessions[0].execute('wr m')

        self.step.genStep("Create a pppoe interface ppp0 on wan0 and ppp1 on wan0")
        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            sess = self.spsessions[sp]
            cmd_x = 'interface %s virtual pppoe' % pppoe[2]
            cmd_y = 'username %s password %s' % (pppoe[5], pppoe[6])
            cmd_z = 'etherdev %s' % pppoe[3]
            self.step.genStep("Config PPPoE %s on %s on %s" % (pppoe[2], pppoe[3], self.sp_name[sp]))
            sess.execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
            sess.execute('wr m', timeout=90)
            time.sleep(10)

        self.__recommendWaitTime()

        self.pppoe_ips = self.__verifyPPPoEIsUp()

        self.step.genStep("Check the current ip route for autop-vxb")
        self.spsessions[0].execute('sh ip route')

        self.step.genStep("Add both the interfaces in Deployment page")
        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            self.step.genStep("Add a pppoe %s to the deployment page on %s" % (pppoe[2],self.sp_name[sp]))
            self.spsessions[sp].execute('no system router %s' % pppoe[4])
            self.spsessions[sp].execute('system router %s create interface %s wan' % (pppoe[4], pppoe[2]))
            self.spsessions[sp].execute('system router %s pppoe %s inbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s outbound-max-bw 2000' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('system router %s pppoe %s security-mode 0' % (pppoe[4], pppoe[1]))
            self.spsessions[sp].execute('wr m', timeout=90)
            time.sleep(10)

        self.step.genStep("Check the current ip route for autop-vxb")
        self.spsessions[0].execute('sh ip route')

        self.step.genStep("Remove both the interfaces from the Deployment page")
        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            self.spsessions[sp].execute('no system router %s' % pppoe[4], timeout=90)
            self.spsessions[sp].execute('wr m', timeout=90)
            time.sleep(10)

        self.pppoe_ips_new = self.__verifyPPPoEIsUp()

        self.step.genStep("Verify PPPoE IP address does not lost.")
        assert_equal(self.pppoe_ips_new, self.pppoe_ips)

        self.step.genStep("Remove PPPoE interfaces")
        for pppoe in self.pppoe_init:
            sp = pppoe[0]
            self.spsessions[sp].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
            self.spsessions[sp].execute('wr m', timeout=90)
            time.sleep(10)

        self.step.genStep("Check the current ip route for autop-vxb")
        ret1 = self.spsessions[0].execute('sh interfaces virtual', timeout=90)
        assert_true('ppp' not in ret1.strip())

        ret2 = self.spsessions[0].execute('sh ip route')
        assert_true('ppp' not in ret2.strip())

        # Set reboot required flag for teardown
        self.reboot_required = 0

    def __verifyPPPoEIsUp(self):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 10):
            output = self.spsessions[0].execute('sh interfaces virtual', timeout=90)
            state_up = output.count('UP')
            self.step.genInfo("Loop: %d, state UP count: %d" % (num + 1, state_up))
            if state_up == 2:
                self.step.genStep("Both the pppoe interfaces should get IP address")
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            self.step.genInfo("Sleep 15 seconds and try again")
            time.sleep(15)
        self.step.genStep("Verify PPPoE interfaces IPs: %s" % ips)
        assert_equal(2, len(ips))
        self.step.genStep("Check the current ip route for autop-vxb")
        self.spsessions[0].execute('sh ip route')
        return ips

    def __recommendWaitTime(self, wait=90):
        # recommend you to wait for some time while adding and removing the interfaces.
        # Race condition might be occurring while adding and removing pppoe interfaces.
        self.step.genStep("Recommend to wait for some time while adding and removing PPPoE interfaces")
        self.step.genStep("Sleep %s seconds" % wait)
        time.sleep(wait)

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

            self.step.genStep("Remove PPPoE interfaces")
            for pppoe in self.pppoe_init:
                sp = pppoe[0]
                self.spsessions[sp].execute('no system router %s' % pppoe[4])
                self.spsessions[sp].execute('no interface %s virtual pppoe' % pppoe[2], timeout=90)
                self.spsessions[sp].execute('wr m', timeout=90)
                time.sleep(10)

            self.step.genStep("Restore interfaces")
            self.__restoreInterfaces(0)

            self.step.genStep("Check the current ip route for autop-vxb")
            self.spsessions[0].execute('sh ip route')

            if self.reboot_required == 1:
                self.__rebootAppliance(0)

            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute("write memory")
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)