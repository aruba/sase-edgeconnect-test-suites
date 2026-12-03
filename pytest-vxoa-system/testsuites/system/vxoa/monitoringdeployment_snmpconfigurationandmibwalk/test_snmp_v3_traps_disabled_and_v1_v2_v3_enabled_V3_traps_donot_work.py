import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_traps_disabled_and_v1_v2_v3_enabled_V3_traps_donot_work
]
class TestSNMPV3TrapsDisabledAndV1V2V3EnabledV3TrapsDonotWork(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3585:SNMPv1/2/3 Enabled, and SNMPv3 Trap Disabled: Verify that v3 traps don't work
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

    def test_SNMPV3TrapsDisabledAndV1V2V3EnabledV3TrapsDonotWork(self):
        #SNMPv1/2Enabled
        self.enableSNMPV1V2()
        self.snmp_v1_walk()
        self.snmp_v2_walk()

        #Add SNMPv3 user
        self.addSNMPV3User()
        #Send command snmpwalk to verify snmpv3 user
        self.snmp_v3_walk()
        #Add SNMPv3 trap
        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)
        self.step.genStep("Verify that v3 traps work")
        self.snmp_v3_trap()

        #Disabled SNMPv3 trap
        self.disableSNMPV3Trap(self.snmpTrapRec[0])

        self.step.genStep("Verify that v3 traps don't work")
        self.isNeedSNMPTrapsFail = True
        self.snmp_v3_trap()