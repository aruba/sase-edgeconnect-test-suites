import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_with_different_combination_auth_privacy
]
class TestSNMPV3WithDifferentCombinationAuthPrivacy(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3583:Four SNMPv3 users with SHA1/AES128, SHA1/DES, MD5/AES128, MD5/DES respecitvely, all should work
    author: xkong
    """
    def init(self):
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.beyond816 = compareApplianceVersion(self.spsessions[0], '8.1.6')


    def test_SNMPV3WithDifferentCombinationAuthPrivacy(self):

        #SHA1/AES128
        self.__setSNMPV3Attributes(self.drive_data ['auth_type'][0],
                                   self.drive_data ['pri_type'][0],
                                   self.drive_data ['auth_pw'][0],
                                   self.drive_data ['pri_pw'][0],
                                   self.drive_data['userName'][0],
                                   self.drive_data['auth_lab_pw'][0],
                                   self.drive_data['pri_lab_pw'][0])
        self.__verifySNMPV3()

        #SHA1/DES
        self.__setSNMPV3Attributes(self.drive_data ['auth_type'][0],
                                   self.drive_data ['pri_type'][0],
                                   self.drive_data ['auth_pw'][0],
                                   self.drive_data ['pri_pw'][0],
                                   self.drive_data['userName'][1],
                                   self.drive_data['auth_lab_pw'][0],
                                   self.drive_data['pri_lab_pw'][0])
        self.__verifySNMPV3()

        if self.beyond816:
            pass
        else:
            #MD5/AES128
            self.__setSNMPV3Attributes(self.drive_data ['auth_type'][1],
                                       self.drive_data ['pri_type'][0],
                                       self.drive_data ['auth_pw'][0],
                                       self.drive_data ['pri_pw'][0],
                                       self.drive_data['userName'][2],
                                       self.drive_data['auth_md5_lab_pw'][0],
                                       self.drive_data['pri_md5_lab_pw'][0])
            self.__verifySNMPV3()

            #MD5/DES
            self.__setSNMPV3Attributes(self.drive_data ['auth_type'][1],
                                       self.drive_data ['pri_type'][0],
                                       self.drive_data ['auth_pw'][0],
                                       self.drive_data ['pri_pw'][0],
                                       self.drive_data['userName'][3],
                                       self.drive_data['auth_md5_lab_pw'][0],
                                       self.drive_data['pri_md5_lab_pw'][0])
            self.__verifySNMPV3()

    def __setSNMPV3Attributes(self, auth_type, pri_type, auth_pw, pri_pw, userName, auth_pw_encipher, pri_pw_encipher):
        self.auth_type = auth_type
        self.pri_type = pri_type
        self.auth_pw = auth_pw
        self.pri_pw = pri_pw
        self.userName = userName
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = auth_pw_encipher
        self.pri_pw_encipher = pri_pw_encipher


    def __verifySNMPV3(self):
        self.addSNMPV3User()
        self.snmp_v3_set()
        self.snmp_v3_get()
        self.snmp_v3_walk()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove SNMP v3 users")
        self.spsessions[0].execute('no snmp-server host %s' % (self.snmpTrapRec[0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.drive_data['userName'][0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.drive_data['userName'][1]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.drive_data['userName'][2]))
        self.spsessions[0].execute('no snmp-server user %s v3' % (self.drive_data['userName'][3]))
        self.spsessions[0].execute('write memory')
        time.sleep(6)