import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_mini,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_disabled_completely_all_traps_fail
]
class TestSNMPDisabledCompletelyAllTrapsFail(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3597:Disable SNMP completely and verify that no traps are received
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']

    def test_SNMPDisabledCompletelyAllTrapsFail(self):
        self.__disableSNMP()
        self.isSendTrapAlarmFail = True
        self.isNeedSNMPTrapsFail = True
        self.step.genStep("Verify that v1/v2 traps don't work")
        self.snmp_trap()

        self.step.genStep("Verify that v3 traps don't work")
        self.snmp_v3_trap()

    def __disableSNMP(self):
        self.step.genStep("Use CLI command to disable snmp")
        self.spsessions[0].execute('no snmp-server enable')
        self.spsessions[0].execute('write memory')
        time.sleep(2)

    def __enableSNMP(self):
        self.step.genStep("Use CLI command to enable snmp")
        self.spsessions[0].execute('snmp-server enable')
        self.spsessions[0].execute('write memory')
        time.sleep(2)

    def removeSNMPConfig(self):
        self.__enableSNMP()
        self.step.genStep("Use CLI command to remove snmp-server host and v3 user")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)
