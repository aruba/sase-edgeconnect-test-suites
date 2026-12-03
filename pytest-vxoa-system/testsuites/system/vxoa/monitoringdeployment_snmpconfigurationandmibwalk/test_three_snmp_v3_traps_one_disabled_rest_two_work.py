import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_three_snmp_v3_traps_one_disabled_rest_two_work
]
class TestThreeSNMPV3TrapsOneDisabledRestTwoWork(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3591:Three SNMPv3 Trap Receivers, first one disabled, rest 2 should receive without any issues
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

    def test_ThreeSNMPV3TrapsOneDisabledRestTwoWork(self):
        #Add SNMPv3 user
        self.addSNMPV3User()

        #Add No.1 SNMPv3 trap
        self.addSNMPTrap(self.snmpTrapRec1[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)

        #Add No.2 SNMPv3 trap
        self.addSNMPTrap(self.snmpTrapRec2[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)

        #Add No.3 SNMPv3 trap
        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)

        self.step.genStep("Verify that v3 trap %s work - No.1" % (self.snmpTrapRec1[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec1)
        self.snmp_v3_trap()

        self.step.genStep("Verify that v3 trap %s work - No.2" % (self.snmpTrapRec2[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec2)
        self.snmp_v3_trap()

        self.step.genStep("Verify that v3 trap %s work - No.3 " % (self.snmpTrapRec[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec)
        self.snmp_v3_trap()

        self.step.genStep("Disable No.1 v3 trap %s" % (self.snmpTrapRec1[0]))
        self.disableSNMPV3Trap(self.snmpTrapRec1[0])

        self.step.genStep("Verify that v3 trap %s does not work - No.1" % (self.snmpTrapRec1[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec1)
        self.isNeedSNMPTrapsFail = True
        self.snmp_v3_trap()

        self.isNeedSNMPTrapsFail = False
        self.step.genStep("Verify that v3 trap %s work - No.2" % (self.snmpTrapRec2[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec2)
        self.snmp_v3_trap()

        self.step.genStep("Verify that v3 trap %s work - No.3" % (self.snmpTrapRec[0]))
        self.snmpTrapRec_sess.close()
        self.snmpTrapRec_sess = self.__getSNMPTrapRecSess(self.snmpTrapRec)
        self.snmp_v3_trap()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove SNMP v3 client")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec1[0]))
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec2[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.userName))
        self.spsessions[0].execute('write memory')
        time.sleep(6)