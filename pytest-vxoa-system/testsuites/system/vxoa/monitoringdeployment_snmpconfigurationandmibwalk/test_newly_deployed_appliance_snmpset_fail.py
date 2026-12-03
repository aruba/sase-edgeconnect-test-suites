import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_newly_deployed_appliance_snmpset_fail
]
class TestNewlyDeloyedApplianceSNMPSetFail(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3598:Newly Deployed Appliance Should not Allow SNMP set-request (snmpset)
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.skip_errors = True
        self.isNeedUpgradeAppliance = True

    def changePrivayType_p(self):
        self.privacyType = self.pri_type
        if self.pri_type == self.drive_data['pri_type'][0]:
            self.privacyType = "aes"

    def test_NewlyDeloyedApplianceSNMPSetFail(self):
        self.step.genStep('Fresh install appliances to %s using upgrade script.' % (self.orig_version))
        UpgradeAppliance.main(['', '-t', self.tb, '-b', self.orig_version])
        self.verifyAppliancesVersion(self.orig_version)

        self.step.genStep('Newly Deployed Appliance Should not Allow SNMP set-request')
        self.changePrivayType_p()
        self.snmp_v1_set_fail()
        self.snmp_v2_set_fail()
        self.snmp_v3_set_fail()

    def snmp_v1_set_fail(self):
        self.step.genStep("Verify command snmpset - v1")
        # snmpset -v 1 -c public <redacted-ip> SNMPv2-MIB::sysName.0 s SEL4-VX1000A-snmp
        setCmd = 'snmpset -v 1 -c public {0} SNMPv2-MIB::sysName.0 s SEL4-VX1000A-snmp'.format(self.hostIP['mgmt_addr'])
        self.step.genInfo(setCmd)
        setVal = self.snmpTrapRec_sess.execute(setCmd)
        assert_true("Error in packet." in setVal or "Timeout" in setVal)

    def snmp_v2_set_fail(self):
        self.step.genStep("Verify command snmpset - v2")
        #snmpset -v 2c -c public <redacted-ip> SNMPv2-MIB::sysName.0 s SEL4-VX1000A-snmp
        setCmd = 'snmpset -v 2c -c public {0} SNMPv2-MIB::sysName.0 s SEL4-VX1000A-snmp'.format(self.hostIP['mgmt_addr'])
        self.step.genInfo(setCmd)
        setVal = self.snmpTrapRec_sess.execute(setCmd)
        assert_true("Error in packet." in setVal or "Timeout" in setVal)

    def snmp_v3_set_fail(self):
        self.step.genStep("Verify command snmpset - v3")
        # snmpset -v 3 -n "" -u admin -a md5 -A <redacted> -x des -X <redacted> -l authPriv <redacted-ip> SNMPv2-MIB::sysContact.0 s "test"
        setCmd = 'snmpset -v 3 -n "" -u {0} -a {1} -A {2} -x {3} -X {4} -l authPriv {5} SNMPv2-MIB::sysContact.0 s "%s"'\
            .format(self.userName, self.auth_type, self.auth_pw, self.privacyType, self.pri_pw, self.hostIP['mgmt_addr'])
        newContact = genRandomChar('alphabet', 8)
        self.step.genInfo(setCmd % newContact)
        setVal = self.snmpTrapRec_sess.execute(setCmd % newContact)
        assert_true("Error in packet." in setVal or "Timeout" in setVal)


