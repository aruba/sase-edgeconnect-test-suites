import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper

pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_add_old_appliance_to_new_gms_check_uda,
    pytest.mark.skip()
]
class TestAppCompoundRulesAppliance817GMS84CheckUDA(SystemVxoaAppCompoundClassificationTemp, TestCase):
    """
    VXOA-41405: Add old appliance to new orch and check UDAs
    author: Roxanne
    appliance: 8.1.7
    gms:8.4
    """

    def init(self):
        self.final_version = '8.1.7'
        self.final_version_gms = '8.4'
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.orig_version_gms = GmsTestGlobals.getGMSVersion()
        self.image = appliancehelper.getLatestImageVersion(self.final_version)
        self.test_version = '8.1.7'
        self.test_version_gms = '8.4'

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.d_ne = [x for x in appliances if x['hostName'].endswith('D')][0]['id']

        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][0]
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = self.drive_data['ip'][0]
        self.src_ip = ""
        self.dst_ip = ""

        # domain: use * in the beginning or end to match everything
        self.either_dns = self.drive_data['domain'][0]
        self.src_dns = ""
        self.dst_dns = ""

        # service
        self.either_address_map = ""
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = self.drive_data['geo_location'][0]
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'Add old appliance to new orch and check UDAs'

        self.confidence = 100

    def test_add_old_appliance_to_new_gms_check_uda(self):
        self.checkCurrentGMSVersion()
        self.checkCurrentApplianceVersion()
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance(exist=False)

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            self.cur_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
            self.cur_version_gms = GmsTestGlobals.getGMSVersion()
            if self.cur_version != self.orig_version:
                self.upgradeToSpecifiedVersion(self.orig_version)
            if self.cur_version_gms == self.orig_version_gms:
                self.deleteAppDefinition()
            if self.cur_version_gms != self.orig_version_gms:
                self.upgradeToSpecifiedGMSVersion(self.orig_version_gms)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)






