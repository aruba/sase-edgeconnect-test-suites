import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.verify_configs_after_ecos_upgrade,
    pytest.mark.verify_configs_after_ecos_upgrade_from_base_version_9_1_10_0,
    pytest.mark.test22_snmp_agent_and_trap
]
class Test22snmpagentandtrap(SystemVxoaEcosUpgradeTemp, TestCase):
    """
    :ECOS Upgrade to Target Release version and verify the features.
    author: Jkumar
    Description Features: SNMP Agent / Trap Testing.

    """

    def setUp(self):
        # self.init()
        self.step = StepGenerator(self.__class__.__doc__)
        self.vxoa_release_version=os.environ['VXOA_BRANCH']
        self.tgs_name = []
        self.vrs_name = []
        self.sps_name=[]

    def test22_snmp_agent_and_trap(self):
        self.sps_name = ['ecve1', 'ecvb2']
        self.tgs_name = ['TGE1']
        self.init()
        self.step.genStep('snmp agent tests')
        out1 = self.tgs[0]['tgsess'].execute('snmpget -v 1 -c public %s sysDescr.0' % self.tb_params['ECVE1-MGMT0'])
        self.step.genStep(out1)
        # assert_true('Silver Peak Systems, Inc. ECV Linux eupval-ecve1' in out1, "error in snmpget")
        self.vxoa_release_version_current = getApplianceVersion(self.spsession[self.sps[0]['name']], "full")
        if compareVersion(self.vxoa_release_version_current, (lab_credentials.get('ip_0444'))):
            assert_true('HPE Aruba Networking EC SD-WAN Model: ECV' in out1, "error in snmpget")
        else:
            assert_true('Silver Peak Systems, Inc. ECV Linux eupval-ecve1' in out1, "error in snmpget")
        snmp_cmd = ' snmpget -v3  -l authPriv -u admin -a SHA -A 123456789101112131415 -x AES -X 123456789101112131415 %s sysUpTime.0' % \
                   self.tb_params['ECVE1-MGMT0']
        out2 = self.tgs[0]['tgsess'].execute(snmp_cmd)
        self.step.genStep(out2)
        assert_true('sysUpTimeInstance = Timeticks:' in out2, "error in snmpget sysUpTimeInstance")
        self.step.genStep('snmp trap tests')
        try:
            snmp_cmd1 = ("snmptrap -v 2c -c public " + lab_credentials.get('ip_1995') + " '' SNMPv2-MIB::coldStart SNMPv2-MIB::sysName.0 s 'MyDevice'")
            out1 = self.tgs[0]['tgsess'].execute(snmp_cmd1)
            assert_true(self.verifyFlowsCount(self.flow_count, src_ip=self.tb_params['TGE1-ETH1'],
                                              dst_ip=self.tb_params['TGB2-ETH1'], sp=self.sps[0], ports=['162']))
            nepk = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            out = getGmsRestSession(GmsRestURL.SNMP % (nepk, 'false'))
            if compareVersion(self.vxoa_release_version_current, (lab_credentials.get('ip_0412'))):
                assert_true(out['trapsink'] == {'sink': {
                    (lab_credentials.get('ip_1906')): {'self': (lab_credentials.get('ip_1906')), 'community': '', 'enable': True, 'type': 'trap-v2c'}}},
                            'trap config error')
                assert_true(out['v3']['users']['admin']['auth_key'] == '',
                            'auth-key not found')
            else:
                # assert_true(out['trapsink'] == {'sink': {
                #     '<redacted-ip>': {'self': '<redacted-ip>', 'community': 'public', 'enable': True, 'type': 'trap-v2c'}}},
                #             'trap config error')
                assert_true(out['trapsink'] == {'sink': {
                    (lab_credentials.get('ip_1906')): {'self': (lab_credentials.get('ip_1906')), 'community': '***', 'enable': True, 'type': 'trap-v2c'}}},
                            'trap config error')
                assert_true(out['v3']['users']['admin']['auth_key'] == '0x332c8199f4d416e26da40727bd42e501e02da087',
                            'auth-key not found')

        except Exception:
            raise
        finally:
            pass

    def tearDown(self):
       pass