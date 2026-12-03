import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import lab_credentials

pytestmark = [
    pytest.mark.FIPS_cyphersuite_snmpv3,
    pytest.mark.skip()
]
class TestSNMPV3ShowCorrectEngineID(FIPSSystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3569:SNMPv3 client discorvery should show correct Engine ID
    SNMP set is diabled from <redacted-ip> and onwards, Hence set should not go through and fails as Unknown
    hence disable the Test
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #Config SNMP v3 user,we need change the password from <redacted> to 0x95df7d7034377d81a08945bef4c002af0f139c9c
        self.auth_pw_encipher = lab_credentials.get('snmp_password')
        self.pri_pw_encipher = lab_credentials.get('snmp_password')

    def __verifyEngineID(self):
        self.step.genStep("Verify the length of Engine ID should be greater than 16.")
        engine_id = self.getEngineID()
        assert_true(len(engine_id) > 16)

    def test_SNMPV3ShowCorrectEngineID(self):
        self.addSNMPV3User()
        self.__verifyEngineID()
        self.snmp_v3_set()
        self.snmp_v3_get()
        self.snmp_v3_walk()