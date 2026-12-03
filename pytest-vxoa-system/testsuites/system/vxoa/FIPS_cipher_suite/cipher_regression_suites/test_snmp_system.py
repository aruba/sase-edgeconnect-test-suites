import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials


pytestmark = [
    pytest.mark.FIPS_cyphersuite_snmpv3,
    pytest.mark.skip()
]
class TestSNMPSystem(FIPSSystemVxoaSNMPV3Temp, TestCase):
    """
    Verify add/delete snmp server (v1,v2c,v3).
    SNMP set is diabled from <redacted-ip> and onwards, Hence set should not go through and fails as Unknown
    hence disable the Test
    """

    def init(self):
        self.auth_type = self.drive_data['auth_type'][0]
        self.pri_type = self.drive_data['pri_type'][0]
        self.auth_pw = self.drive_data['auth_pw'][0]
        self.pri_pw = self.drive_data['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        # Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = lab_credentials.get('snmp_password')
        self.pri_pw_encipher = lab_credentials.get('snmp_password')

    def test_SNMPSystem(self):
        self.snmp_v1_get()
        self.snmp_v1_walk()
        self.snmp_v2_get()
        self.snmp_v2_walk()

        # Add SNMPv3 user
        self.addSNMPV3User()
        self.snmp_v3_set()
        self.snmp_v3_get()
        self.snmp_v3_walk()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove SNMP v3 client")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)


