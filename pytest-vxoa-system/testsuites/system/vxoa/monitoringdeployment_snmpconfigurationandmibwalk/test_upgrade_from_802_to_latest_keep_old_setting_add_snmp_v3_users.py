import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import UpgradeAppliance
import appliancehelper

pytestmark = [
    pytest.mark.systemtest_vxoa_snmp,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_mini,
    pytest.mark.monitoringdeployment_snmpconfigurationandmibwalk_common,
    pytest.mark.test_upgrade_from_802_to_latest_keep_old_setting_add_snmp_v3_users,
    pytest.mark.skip()
]
class TestUpgradeFrom802ToLatestKeepOldSettingAddSNMPV3(SystemVxoaSNMPV3Temp, TestCase):
    """
    vxoa-3601:Upgrade From 8.0.2 to Latest Release Should Have Old SNMP Settings Intact, New v3 Users Can be Added
    author: xkong
    """
    def init(self):
        self.auth_type = self.drive_data ['auth_type'][0]
        self.pri_type = self.drive_data ['pri_type'][0]
        self.auth_pw = self.drive_data ['auth_pw'][0]
        self.pri_pw = self.drive_data ['pri_pw'][0]
        self.userName = self.drive_data['userName'][0]
        self.snmpTrapRec = self.drive_data['snmpTrapRec']
        self.auth_pw_encipher = self.drive_data['auth_lab_pw'][0]
        self.pri_pw_encipher = self.drive_data['pri_lab_pw'][0]
        self.beyond816 = compareApplianceVersion(self.spsessions[0], '8.1.6')

        self.test_version = (lab_credentials.get('ip_0273') + "_59017")
        self.isNeedUpgradeAppliance = True

    def test_UpgradeFrom802ToLatestKeepOldSettingAddSNMPV3(self):
        self.step.genStep('Fresh install appliances to %s using upgrade script.' % (self.test_version))
        for session in self.spsessions:
            image_url = self.image_url % (self.test_version, self.test_version)
            UpgradeAppliance.upgrade_func(session, self.test_version, image_url)
        self.verifyAppliancesVersion(self.test_version)

        self.step.genStep("Verify snmp v3 don't walk in version %s" % (self.test_version))
        self.isNeedSNMPV3WalkFail = True
        self.snmp_v3_walk()

        self.step.genStep("Enabled snmp v3 user %s in version %s" % (self.userName, self.test_version))
        self.addSNMPV3User()
        self.verifySNMPV3WalkOK()

        self.step.genInfo('Upgrade appliance to latest release %s' % (self.orig_version))
        self.image_url = "http://mi3/builds/latest/%s/image-%s.img"
        #self.__installImage("<redacted-ip>_60559")
        self.upgradeApplianceAndSaveDBData()

        self.verifyAppliancesVersion(self.orig_version)

        self.step.genStep("Verify snmp v3 user %s in version %s" % (self.userName, self.orig_version))
        if self.beyond816:
            self.verifySNMPV3UserExist()
        else:
            self.verifySNMPV3WalkOK()

        self.userName = self.drive_data['userName'][1]
        self.addSNMPV3User()
        self.snmp_v3_walk()

    def removeSNMPConfig(self):
        self.step.genStep("Use CLI command to remove snmp v3 user")
        self.spsessions[0].execute('no snmp-server user %s v3' % ( self.drive_data['userName'][0]))
        self.spsessions[0].execute('no snmp-server user %s v3' % ( self.drive_data['userName'][1]))
        self.spsessions[0].execute('write memory')
        time.sleep(6)

