import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.TestConfigPPPoEOnWan0
]
class TestConfigPPPoEOnWan0(TestCase):
    """
    vxoa-4575:Config PPPoE interface on wan0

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
            [self.pppoe_user, self.pppoe_pwd, 'bba1', 1, 2, 'pool1', self.vxb_wan0]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1

    def test_ConfigPPPoEOnWan0(self):
        self.step.genStep("Config PPPoE on %s" % self.vrs_name[0])
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Config PPPoE on %s on %s" % (self.pppoe_if, self.sp_name[0]))
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
        time.sleep(10)
        self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        time.sleep(10)

        self.step.genStep("Add a pppoe interface to the deployment page on %s" % self.sp_name[0])
        self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
        self.spsessions[0].execute('system router %s create interface %s wan' % (self.pppoe_rtr, self.pppoe_name))
        self.spsessions[0].execute('system router %s pppoe %s inbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s outbound-max-bw 2000' % (self.pppoe_rtr, self.pppoe_id))
        self.spsessions[0].execute('system router %s pppoe %s security-mode 0' % (self.pppoe_rtr, self.pppoe_id))
        time.sleep(10)

        self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        vxa_wan0_rtr = self.__getILRMRouterName(self.spsessions[0], 'wan0')
        self.spsessions[0].execute('no system router %s' % vxa_wan0_rtr)

        self.step.genStep("Sleep 60 seconds for getting ip address for PPPoE %s" % self.pppoe_name)
        time.sleep(60)

        self.__verifyPPPoE()

        ret2 = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret2, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, pppoe_ip))
        assert_true(pppoe_ip != '')

        if pppoe_ip != '' and pppoe_ip != '0.0.0.0':
            self.reboot_required = 0

    def __verifyPPPoE(self, exp_state='UP', exp_cnt=1):
        self.step.genStep("Loop 10 times in every 15 seconds to show interface virtual")
        ips = []
        for num in range(0, 10):
            output = self.spsessions[0].execute('show interfaces virtual', timeout=60)
            state_cnt = output.count(exp_state)
            self.step.genInfo("Loop: %d, State: %s, Count/Expected: %d/%d" % (num + 1, exp_state, state_cnt, exp_cnt))
            if state_cnt == exp_cnt:
                ips = re.findall(r'Local IP:\s*?([0-9.]+)', output, re.M)
                break
            else:
                self.step.genInfo("Sleep 15 seconds and try again")
                time.sleep(15)
        self.step.genStep("Verify PPPoE interface IPs: %s" % ips)
        assert_equal(len(ips), exp_cnt)

    def __getILRMRouterName(self, spsession, interfaceName='lan0'):
        self.step.genStep('Get Router Name rtr1/rtr2/rtr3/... by interface name lan0/wan0/lan1/wan1/...')
        rtr_ret = ''
        response = spsession.execute('show running-config')
        rtr_config = response.split('\r\n')
        for row in rtr_config:
            if 'system router rtr' in row.strip() and 'create interface %s' % interfaceName in row.strip():
                self.step.genInfo("Matched for %s: %s" % (interfaceName, row.strip()))
                rtr_ret = re.findall(r"system router\s(\w+)", row.strip())[0]
                break
        return rtr_ret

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

            self.step.genStep("Remove PPPoE interface %s" % self.pppoe_name)
            self.spsessions[0].execute('no system router %s' % self.pppoe_rtr)
            self.spsessions[0].execute('no interface %s virtual pppoe' % self.pppoe_name, timeout=90)
            self.spsessions[0].execute('wr m', timeout=90)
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