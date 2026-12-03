import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v1_v2_v3_traps_enabled_and_v1_v2_v3_enabled_all_traps_work
]
class TestSNMPV1V2V3TrapsEnabledAndV1V2V3EnabledAllTrapsWork(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3587:SNMPv1/2/3 Traps Enabled, and SNMPv1/2/3 Enabled: Verify that v1/v2/v3 traps work
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][4]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #SNMP trap can't add the same host (IP address)
        self.snmpTrapRec1 = self.drive_data['snmpTrapRec1']
        self.snmpTrapRec2 = self.drive_data['snmpTrapRec2']
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]

        self.removeSNMPConfig()

    def __getSNMPTrapRecSess(self,snmpTrapRe):
        snmpTrapRec_sess = session.Traffic_Generator({'mgmt_addr':snmpTrapRe[0], 'login':snmpTrapRe[1], 'password':snmpTrapRe[2]})
        return  snmpTrapRec_sess

    def test_SNMPV1V2V3TrapsEnabledAndV1V2V3EnabledAllTrapsWork(self):
        #SNMPv1/2Enabled
        self.enableSNMPV1V2()

        #Add SNMPv3 user
        self.addSNMPV3User()

        #Add SNMPv1 trap
        self.addSNMPTrap(self.snmpTrapRec1[0], self.drive_data['snmpVersion'][0], self.userName, self.commStr)

        #Add SNMPv2 trap
        self.addSNMPTrap(self.snmpTrapRec2[0], self.drive_data['snmpVersion'][1], self.userName, self.commStr)

        #Add SNMPv3 trap
        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)

        self.step.genStep("Verify that v1 traps work")
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec1)
        self.snmp_v1_walk()
        self.snmp_trap()

        self.step.genStep("Verify that v2 traps work")
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec2)
        self.snmp_v2_walk()
        self.snmp_trap()

        self.step.genStep("Verify that v3 traps work")
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec)
        self.snmp_v3_walk()
        self.snmp_v3_trap()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove SNMP v3 client")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec1[0]))
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec2[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('no snmp-server enable')
        self.spsessions[0].execute('write memory')
        time.sleep(6)