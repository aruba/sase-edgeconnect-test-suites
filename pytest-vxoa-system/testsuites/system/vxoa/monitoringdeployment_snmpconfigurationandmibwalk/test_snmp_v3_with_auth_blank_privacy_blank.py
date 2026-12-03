import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.snmp_v3_with_auth_blank_privacy_blank
]
class TestSNMPV3WithAuthBlankPrivacyBlank(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3579:SNMPv3 user with blank Authentication and Privacy password
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = '\"\"'
        self.pri_pw = '\"\"'
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.auth_pw_encipher = '\"\"'
        self.pri_pw_encipher = '\"\"'

        self.isNeedSNMPV3WalkFail = True

    def addSNMPV3User(self):
        self.step.genStep("Use CLI command to configure SNMPv3 user %s with auth %s privacy %s" % (self.userName, self.auth_type, self.pri_type))
        self.spsessions[0].execute('snmp-server user %s v3 enable' % (self.userName))
        ##snmp-server user admin v3 encrypted auth sha ""
        self.spsessions[0].execute('snmp-server user {0} v3 encrypted auth {1} {2}'.format(self.userName, self.auth_type, self.auth_pw_encipher))
        self.spsessions[0].execute('write memory')
        time.sleep(6)

    def test_SNMPV3WithAuthBlankPrivacyBlank(self):
        self.addSNMPV3User()
        self.snmp_v3_walk()