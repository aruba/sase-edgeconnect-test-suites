import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.TestSNMPSystem
]
class TestSNMPSystem(SystemVxoaSNMPV3Temp, TestCase):
    """
    Verify add/delete snmp server (v1,v2c,v3).
    author: ekundel
    Testlink: vxoa-3012, vxoa-3013, vxoa-3014
    """

    def init(self):
        self.auth_type = self.drive_data['auth_type'][0]
        self.pri_type = self.drive_data['pri_type'][0]
        self.auth_pw = self.drive_data['auth_pw'][0]
        self.pri_pw = self.drive_data['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.snmpTrapRec1 = self.drive_data['snmpTrapRec1']
        self.snmpTrapRec2 = self.drive_data['snmpTrapRec2']
        # Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]

    def __getSNMPTrapRecSess(self, snmpTrapRe):
        snmpTrapRec_sess = session.Traffic_Generator(
            {'mgmt_addr': snmpTrapRe[0], 'login': snmpTrapRe[1], 'password': snmpTrapRe[2]})
        return snmpTrapRec_sess

    def test_SNMPSystem(self):
        # Add SNMPv1 trap
        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][0], self.userName, self.commStr)

        # Add SNMPv2 trap
        self.addSNMPTrap(self.snmpTrapRec1[0], self.drive_data['snmpVersion'][1], self.userName, self.commStr)
        time.sleep(25)
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec)
        self.snmp_trap()
        self.snmp_v1_get()
        self.snmp_v1_walk()
        self.snmpTrapRec_sess.close()

        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec1)
        self.snmp_trap()
        self.snmp_v2_get()
        self.snmp_v2_walk()

        # Add SNMPv3 user
        self.addSNMPV3User()
        self.snmp_v3_set()
        self.snmp_v3_get()
        self.snmp_v3_walk()
        self.snmpTrapRec_sess.close()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove SNMP v3 client")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec1[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)


