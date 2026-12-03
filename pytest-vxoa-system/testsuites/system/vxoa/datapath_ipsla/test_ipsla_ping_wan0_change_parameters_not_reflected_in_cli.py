import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_ipsla,
    pytest.mark.systemtest_vxoa_ipsla_mini_reg,
    pytest.mark.systemtest_vxoa_ipsla_ping,
    pytest.mark.test_ipsla_ping_wan0_change_parameters_not_reflected_in_cli
]
class TestIpslaPingWan0ChangeParametersNotReflectedInCLI(TestCase):
    """
    VXOA-50796: Automation task for CFD VXOA-50214 Changing IP SLA parameters not reflected in CLI
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        # SPs
        self.sp_name = ['offshore3-vxb']
        self.sps = []
        for name in self.sp_name:
            sp_conf = ApMgmGlobals.getApplianceByIndex(name)
            self.sps.append(sp_conf)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.beyond_814 = compareApplianceVersion(self.spsessions[0], '8.1.4')
        self.beyond_8310 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0374')))
        self.beyond_9350 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0426')))
        if not self.beyond_814:
            self.step.genStep('Stoping testing the function of IP SLA because no IP SLA on this version.')
            sys.exit(0)

        self.ip_sla_cfg = {
            '0': [
                'ip-tracking manager MGR_ip-monitor_5',
                'ip-tracking operation OPR_ip-monitor_6'
            ],
            '13': [
                'ip-tracking manager MGR_ip-monitor_5 attributes operation=OPR_ip-monitor_6;up-action=def-alarm;dn-action=alarm;interval=30',
                ('ip-tracking operation OPR_ip-monitor_6 attributes type=ip-monitor;ip-monitor-ip=' + lab_credentials.get('ip_0013') + ';ka=1;up-thresh=3;dn-thresh=30;port-name=wan0')
            ],
            '15': [
                'ip-tracking manager MGR_ip-monitor_5 attributes operation=OPR_ip-monitor_6;up-action=def-alarm;dn-action=alarm;interval=30',
                ('ip-tracking operation OPR_ip-monitor_6 attributes type=ip-monitor;ip-monitor-ip=' + lab_credentials.get('ip_0013') + ';ka=1;up-thresh=5;dn-thresh=30;port-name=wan0')
            ],
            '23': [
                'ip-tracking manager MGR_ip-monitor_5 attributes operation=OPR_ip-monitor_6;up-action=def-alarm;dn-action=alarm;interval=30',
                ('ip-tracking operation OPR_ip-monitor_6 attributes type=ip-monitor;ip-monitor-ip=' + lab_credentials.get('ip_0120') + ';ka=1;up-thresh=3;dn-thresh=30;port-name=wan0')
            ],
            '25': [
                'ip-tracking manager MGR_ip-monitor_5 attributes operation=OPR_ip-monitor_6;up-action=def-alarm;dn-action=alarm;interval=30',
                ('ip-tracking operation OPR_ip-monitor_6 attributes type=ip-monitor;ip-monitor-ip=' + lab_credentials.get('ip_0120') + ';ka=1;up-thresh=5;dn-thresh=30;port-name=wan0')
            ]
        }

        self.restoreInterfaces()

    def restoreInterfaces(self, sp=0):
        self.step.genStep('Restore interfaces before testing')
        list(map(lambda x: self.spsessions[sp].execute('no system router rtr%s' % x), list(range(0, 5))))
        # We need to remove rtr_lan0/rtr_wan0/rtr_lan1/rtr_wan1 on some lower VXOA Branches;
        list(map(lambda y: self.spsessions[sp].execute('no system router rtr_%s' % y), ['wan0', 'wan1', 'lan0', 'lan1']))
        self.spsessions[sp].execute('write memory')
        # And then restore config
        sp_db_init = self.sps[sp]['init_script'].split('\r\n')
        cmds = [x for x in sp_db_init if 'system router' in x or 'label' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))
        cmds = [x for x in sp_db_init if 'wccp' in x or 'vrrp' in x]
        list(map(lambda x: self.spsessions[sp].execute(x), cmds))
        self.spsessions[sp].execute('write memory')
        time.sleep(30)

    def test_IpslaPingWan0ChangeParametersNotReflectedInCLI(self):
        self.step.genStep('Reboot the appliance freshly without any IP_SLA on WAN0 interface')
        self.cleanUpAllIPSLA()

        self.step.genStep(('Create IP_SLA to ping ' + lab_credentials.get('ip_0013') + ' with default intervals(Track interval: 1 and UP threshold: 3)'))
        self.configIPSLAForPing('13')

        self.step.genStep('Run command "sh ip-tracking ipsla-ip-debug"')
        self.step.genStep('Verify that UI and CLI threshold parameters are matching')
        self.verifyIPSLAUPThreshold(3)

        self.step.genStep(('IP_SLA is DOWN because ' + lab_credentials.get('ip_0013') + ' is not reachable , ignore it'))

        self.step.genStep('Edit IP_SLA and change UP-threshold from 3 to 5 in UI')
        self.configIPSLAForPing('15')

        self.step.genStep('Make sure that changes are reflected in CLI , UP threshols: 5')
        self.verifyIPSLAUPThreshold(5)

        self.step.genStep(('Delete IP_SLA with ping ' + lab_credentials.get('ip_0013') + ' and interface wan0'))
        self.deleteIPSLARule()

        self.step.genStep('Now there is no IP_SLA with interface wan0')
        applianceCliToShell(self.spsessions[0])
        ret_cnt = self.spsessions[0].execute('sc sh ip-tracking manager | grep wan0 | wc -l')
        applianceShellToCli(self.spsessions[0])
        assert_equal(0, int(ret_cnt))

        self.step.genStep(('Now create another new IP_SLA to ping ' + lab_credentials.get('ip_0120') + ' with the same interface wan0'))
        self.configIPSLAForPing('23')

        self.step.genStep('Make sure that UI and CLI threshold parameters are matching.')
        self.verifyIPSLAUPThreshold(3)

        self.step.genStep('Edit IP_SLA and change UP-threshold value from 3 to 5')
        self.configIPSLAForPing('25')

        self.step.genStep('Make sure that changes are reflected in CLI , UP threshols: 5')
        self.step.genStep('In failed Images, changes are not reflected in CLI, UP threshold value is 3 instead of 5')
        self.verifyIPSLAUPThreshold(5)

    def cleanUpAllIPSLA(self):
        applianceCliToShell(self.spsessions[0])
        ip_sla_ret = self.spsessions[0].execute('sc sh ip-tracking manager | grep monitor_')
        ip_sla_rows = ip_sla_ret.splitlines()
        for ip_sla in ip_sla_rows:
            ip_sla_1 = ip_sla.strip().split()[0].strip()
            ip_sla_2 = ip_sla.strip().split()[1].strip()
            if ip_sla_1.startswith('Manager') and ip_sla_2.startswith('MGR_'):
                self.spsessions[0].execute('sc no ip-tracking manager %s' % ip_sla_2)
            elif ip_sla_1.startswith('Operation') and ip_sla_2.startswith('OPR_'):
                self.spsessions[0].execute('sc no ip-tracking operation %s' % ip_sla_2)
            elif ip_sla_1.startswith('Action'):
                self.spsessions[0].execute('sc no ip-tracking action %s' % ip_sla_2)
        applianceShellToCli(self.spsessions[0])

    def configIPSLAForPing(self, test_key='13'):
        self.step.genStep('Add IP SLA rule for Ping monitor on appliance.')
        list(map(lambda x: self.spsessions[0].execute(x), self.ip_sla_cfg[str(test_key)]))

    def verifyIPSLAUPThreshold(self, exp_ut=3):
        self.step.genStep('Get IP SLA UP threshold')
        time.sleep(30)
        applianceCliToShell(self.spsessions[0])
        grep_up_threshold = 'Mark Up after X Sequential Successes' if self.beyond_9350 else 'Ping UP threshold'
        ret_ut = self.spsessions[0].execute('sc sh ip-tracking ipsla-ip-debug | grep "%s"' % grep_up_threshold)
        applianceShellToCli(self.spsessions[0])
        act_ut = int(ret_ut.split(':')[-1].strip())
        self.step.genInfo('UP threshold, act: %s, exp: %s' % (act_ut, exp_ut))
        assert_equal(act_ut, exp_ut)

    def deleteIPSLARule(self):
        self.step.genStep('Delete IP SLA on appliance')
        list(map(lambda x: self.spsessions[0].execute('no %s' % x), self.ip_sla_cfg['0']))
        time.sleep(10)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.cleanUpAllIPSLA()
            self.restoreInterfaces()
            self.step.genStep('Close Appliances.')
            for sess in self.spsessions:
                sess.execute('write memory')
                sess.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
