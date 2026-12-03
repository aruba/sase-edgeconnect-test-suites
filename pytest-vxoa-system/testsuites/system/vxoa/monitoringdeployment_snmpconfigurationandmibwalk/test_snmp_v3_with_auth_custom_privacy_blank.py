import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_mini,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_with_auth_custom_privacy_blank
]
class TestSNMPV3WithAuthCustomPrivacyBlank(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3581:SNMPv3 user with custom Authentication and blank Privacy password
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][1]
        #If we set the value of Authentication password as custom,
        #the blank value of Privacy password will be changed to the same value with Authentication password automatically
        self.pri_pw = self.auth_pw
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.auth_pw_encipher = self.drive_data['auth_custompw_pw'][0]
        self.pri_pw_encipher = '\"\"'

    def addSNMPV3User(self):
        self.step.genStep("Use CLI command to configure SNMPv3 user %s with auth %s privacy %s" % (self.userName, self.auth_type, self.pri_type))
        self.spsessions[0].execute('snmp-server user %s v3 enable' % (self.userName))
        #snmp-server user admin v3 encrypted auth sha 0x95df7d7034377d81a08945bef4c002af0f139c9c priv des
        self.spsessions[0].execute('snmp-server user {0} v3 encrypted auth {1} {2} priv {3}'.format(self.userName, self.auth_type, self.auth_pw_encipher, self.pri_type))
        self.spsessions[0].execute('write memory')
        time.sleep(6)

    def test_SNMPV3WithAuthCustomPrivacyBlank(self):
        self.addSNMPV3User()
        self.snmp_v3_walk()
        self.snmp_v3_set()
        self.snmp_v3_get()