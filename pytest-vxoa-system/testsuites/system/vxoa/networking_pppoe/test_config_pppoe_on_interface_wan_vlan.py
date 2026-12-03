import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.cli_dependency import *
from api.common.vrcli import *
import re


pytestmark = [
    pytest.mark.systemtest_vxoa_pppoe,
    pytest.mark.networking_pppoe_mini,
    pytest.mark.TestConfigPPPoEOnWanVlan
]
class TestConfigPPPoEOnWanVlan(TestCase):
    """
    VXOA-48349: pppd process does not start when PPPoE is configured using a tagged Ethernet Device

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
        #self.step.genInfo('Testbed Params: %s' % self.tb_params)
        self.vxa_wan0 = self.tb_params['vxa-wan0-ip']
        self.vxa_vlan100 = (lab_credentials.get('ip_0595'))
        # PPPoE settings
        self.pppoe_id = 0
        self.pppoe_name = 'ppp0'
        self.pppoe_if = 'wan0.100'
        self.pppoe_rtr = 'rtr3'
        self.pppoe_user = 'admin'
        self.pppoe_pwd = lab_credentials.get('lab_password')
        self.pppoe_auth = 'pap'
        self.pppoe_config = [
            # [user, pwd, 'bba-group', 'virtual-template', 'GigabitEthernet', 'address pool', 'ip']
            [self.pppoe_user, self.pppoe_pwd, 'bba2', 2, 2.100, 'pool2', self.vxa_vlan100]
        ]
        # we need to reboot appliance after pppoe FAIL
        self.reboot_required = 1

    def test_ConfigPPPoEOnWanVlan(self):
        self.step.genStep("Create a VLAN interface on wan0 interface with VLAN id 100")
        #self.spsessions[0].execute('system router rtr2 create interface wan0 wan')
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0595') + ' /24 nexthop ' + lab_credentials.get('ip_0596') + ' vlan 100'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0595') + ' inbound-max-bw 0'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0595') + ' outbound-max-bw 4000'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0595') + ' security-mode 0'))
        self.spsessions[0].execute(('system router rtr2 ip ' + lab_credentials.get('ip_0595') + ' zone 0'))

        self.step.genStep("Create a VLAN interface with VLAN id 100 on Virtual Router")
        configVRPPPoE(self.vrs[0]['vr_sess'], self.pppoe_config[0], self.pppoe_auth)

        self.step.genStep("Create a PPPoE interface on VLAN interface wan0.100")
        cmd_x = 'interface %s virtual pppoe' % self.pppoe_name
        cmd_y = 'username %s password %s' % (self.pppoe_user, self.pppoe_pwd)
        cmd_z = 'etherdev %s' % self.pppoe_if
        self.spsessions[0].execute('no %s' % cmd_x, timeout=90)
        self.spsessions[0].execute('wr m', timeout=90)
        time.sleep(10)
        self.spsessions[0].execute('%s %s %s' % (cmd_x, cmd_y, cmd_z), timeout=90)
        self.spsessions[0].execute('wr m', timeout=90)
        time.sleep(10)

        #self.step.genStep("Remove wan0 from %s" % self.sp_name[0])
        #self.spsessions[0].execute('no system router rtr2')

        self.step.genStep("Sleep 60 seconds for getting ip address for PPPoE %s" % self.pppoe_name)
        time.sleep(60)

        self.step.genStep("Verify that the PPPoE interface has IP address")
        self.__verifyPPPoE()

        ret2 = self.spsessions[0].execute('sh interfaces %s' % self.pppoe_name)
        pppoe_ip = re.findall(r'IP[v4]* address:\s*?([0-9.]+)', ret2, re.M)[0]
        self.step.genStep("Verify PPPoE %s ip address: %s" % (self.pppoe_name, pppoe_ip))
        assert_true(pppoe_ip != '')

        if pppoe_ip != '' and pppoe_ip != ('0.0.0.0'):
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

    def __rebootAppliance(self, sp):
        self.step.genStep("Reboot appliance")
        self.spsessions[sp].execute('wr m')
        self.spsessions[sp].execute('reboot')
        time.sleep(10)
        self.step.genStep("Waiting for appliances to reboot")
        session.waitForAppliancesToReboot([self.spsessions[sp]])
        self.step.genStep("Wait 60 seconds to reboot %s" % self.sp_name[sp])
        time.sleep(60)
        self.step.genStep("Regain appliance %s session" % self.sp_name[sp])
        self.spsessions[sp].close()
        self.spsessions[sp] = ApplianceSession(self.sps[sp])

    def __restoreInterfaces(self, sp=0):
        self.step.genStep("Restore interfaces on %s" % self.sp_name[sp])
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(1, 3))))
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