import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_with_auth_custom_privacy_custom
]
class TestSNMPV3WithAuthCustomPrivacyCustom(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3582:SNMPv3 user with custom Authentication and Privacy password
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][1]
        self.pri_pw = self.drive_data ['pri_pw'][1]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        #Config SNMP v3 user,the password should be encrypted
        self.auth_pw_encipher = self.drive_data['auth_custompw_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_custompw_pw'][0]

    def test_SNMPV3WithAuthCustomPrivacyCustom(self):
        self.addSNMPV3User()
        self.snmp_v3_set()
        self.snmp_v3_get()
        self.snmp_v3_walk()