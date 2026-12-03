import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_snmp_v3_with_snmp_v3_receiver_enabled_correct_OID_info
]
class TestSNMPV3WithSNMPV3ReceiverEnabledCorrectOIDInfo(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3594:SNMPv3 with SNMPv3 receiver enabled: Do SNMPWALK, verify that OID's contains correct information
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


    def test_SNMPV3WithSNMPV3ReceiverEnabledCorrectOIDInfo(self):
        self.addSNMPV3User()
        #Send command snmpwalk to verify snmpv3 use
        self.snmp_v3_walk()
        self.addSNMPTrap(self.snmpTrapRec[0], self.drive_data['snmpVersion'][2], self.userName, self.commStr)
        self.step.genStep("Verify that v3 traps work")
        self.snmp_v3_trap()

        self.__verifyOIDInfo()

    def __verifyOIDInfo(self):
        self.step.genStep("verify that OID's contains correct information")
        walkCmd = "snmpwalk -v 3 -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5}".format(self.userName, self.auth_type, self.auth_pw, 'aes', self.pri_pw, self.hostIP['mgmt_addr'])
        self.step.genInfo(walkCmd)
        sResp = self.snmpTrapRec_sess.execute(walkCmd)
        self.step.genInfo(sResp)
        infoList = sResp.split('\r\n')
        oidVal = 0
        for i,item in enumerate(infoList):
            if "OID:" in item:
                oidVal += 1
            if i > 20:
                break
        self.step.genInfo('Get the OID count : %s' %(oidVal))
        assert_true(oidVal==9 or 11)
