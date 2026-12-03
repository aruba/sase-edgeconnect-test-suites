import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_v3_with_snmp_v3_receiver_enabled_correct_traps_info
]
class TestSNMPV3WithSNMPV3ReceiverEnabledCorrectTrapsInfo(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3595:SNMPv3 with SNMPv3 receiver enabled: Generate some Traps and verify they contain correct information
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][4]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]

    def test_SNMPV3WithSNMPV3ReceiverEnabledCorrectTrapsInfo(self):
        self.addSNMPV3User()
        #Send command snmpwalk to verify snmpv3 use
        self.snmp_v3_walk()

        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)
        self.step.genStep("Generate some Traps and verify they contain correct information")
        self.snmp_v3_trap()


