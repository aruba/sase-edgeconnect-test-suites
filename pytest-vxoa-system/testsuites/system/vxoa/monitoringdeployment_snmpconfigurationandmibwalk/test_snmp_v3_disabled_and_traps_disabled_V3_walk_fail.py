import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_mini,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_v3_disabled_and_snmp_traps_disabled_V3_walk_fail
]
class TestSNMPV3DisabledAndTrapsDisabledV3WorkFail(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3592:Disable SNMP3 and SNMP traps and verify that SNMP walk doesn't succeed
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

    def test_SNMPV3DisabledAndTrapsDisabledV3WorkFail(self):
        #SNMPv1/2Enabled
        self.enableSNMPV1V2()
        self.snmp_v1_walk()
        self.snmp_v2_walk()

        #Add SNMPv3 user
        self.addSNMPV3User()
        self.snmp_v3_walk()

        self.step.genStep("Use CLI command to disable SNMP v3 user" )
        self.spsessions[0].execute('no snmp-server user admin v3 enable')
        self.spsessions[0].execute('write memory')

        self.step.genStep("Verify that v3 walk doesn't succeed")
        self.isNeedSNMPV3WalkFail = True
        self.snmp_v3_walk()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove snmp-server host and v3 user")
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)
