import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_mini,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v1_v2_disabled_v3_enabled_v3_work
]
class TestSNMPV1V2DisabledV3EnableV3Work(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3589:Disable SNMPv1/V2 and enable SNMPv3 and verify access is granted only using v3
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]

    def test_SNMPV1V2DisabledV3EnableV3Work(self):
        #SNMPv1/2 Disabled
        self.disableSNMPV1V2()
        self.isNeedSNMPV1V2WalkFail = True
        self.step.genStep("Verify the snmp v1/v2 are disabled")
        self.snmp_v1_walk()
        self.snmp_v2_walk()

        #Add SNMPv3 user
        self.addSNMPV3User()
        #Send command snmpwalk to verify snmpv3 user
        self.snmp_v3_walk()

    def removeSNMPConfig(self):
        self.enableSNMPV1V2()
        self.step.genStep("Use CLI command to remove snmp-server host and v3 user")
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)
