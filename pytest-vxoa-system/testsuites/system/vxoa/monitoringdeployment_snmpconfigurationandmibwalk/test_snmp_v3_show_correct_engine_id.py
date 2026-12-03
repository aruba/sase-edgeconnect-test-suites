import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_show_correct_engine_id
]
class TestSNMPV3ShowCorrectEngineID(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3569:SNMPv3 client discorvery should show correct Engine ID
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
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]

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