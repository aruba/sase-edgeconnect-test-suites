import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper

pytestmark = [
    pytest.mark.application_compound_classification_upgrade,
    pytest.mark.test_upgrade_from_817_to_819_create_different_rules_with_ip_range_on_different_appliance,
    pytest.mark.skip()
]
class TestAppCompoundRulesCreateDifferentRulesWithIPRange819(SystemVxoaAppCompoundClassificationTemp, TestCase):
    """
    VXOA-41428: Create different rules with IP range on different appliance and see how it get merged after upgrade
    author: Roxanne
    """

    def init(self):
        self.final_version = '8.1.9'
        self.final_version_gms = '8.5'
        self.orig_version = getApplianceVersion(self.spsessions[0], 'first_3d_str')
        self.orig_version_gms = GmsTestGlobals.getGMSVersion()
        #self.image = appliancehelper.getLatestImageVersion(self.final_version)
        self.image = self.getReleaseImageVersion(self.final_version)
        self.test_version = '8.1.7'
        self.test_version_gms = '8.2'
        self.app_name1 = "udatest_spa"
        self.app_name2 = "udatest_spd"
        self.src_ip1 = (lab_credentials.get('ip_2381') + "/32")
        self.dst_ip1 = (lab_credentials.get('ip_2383') + "/32")
        self.src_ip2 = (lab_credentials.get('ip_2405') + "-7")
        self.dst_ip2 = (lab_credentials.get('ip_2408') + "-56")

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.a_ne = [x for x in appliances if x['hostName'].endswith('A')][0]['id']
        self.d_ne = [x for x in appliances if x['hostName'].endswith('D')][0]['id']

    def createUDATemplate(self):
        self.step.genStep("Create UDA template on GMS.")
        templateGroup = {
            "name": "Default Template Group",
            "templates": [
                {"name": "userApps",
                 "valObject":
                     {"data": {
                         "1000":
                             {"self": 1000,
                              "name": self.app_name1,
                              "proto": "ip",
                              "src_ip_range": self.src_ip1,
                              "dst_ip_range": self.dst_ip1,
                              "dscp": "be",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1010":
                             {"self": 1010,
                              "name": self.app_name2,
                              "proto": "ip",
                              "src_ip_range": self.src_ip2,
                              "dst_ip_range": self.dst_ip2,
                              "dscp": "be",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"}
                     },
                         "options": {"merge": True, "templateApply": False, "delDependent": True}
                     }
                 }]}
        template = "Default%20Template%20Group"
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % template, templateGroup)

        self.step.genStep("Apply UDA template to SPA and SPD.")
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % template, ["userApps"])
        postGmsRestSession(GmsRestURL.TEMPLATE_APPLY_TEMPLATEGROUPS % (self.a_ne, template), {})
        postGmsRestSession(GmsRestURL.TEMPLATE_APPLY_TEMPLATEGROUPS % (self.d_ne, template), {})

    def verifyAppDefinitionMigratedOnGMS(self):
        self.step.genStep("Verify UDA is migrated successfully on GMS Application Definition Compound.")
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)
        self.step.genInfo("compoundData: %s" % compoundData)
        assert_true(self.app_name1 == list(compoundData.values())[0]['name'])
        assert_true('Migrated from UDA.' == list(compoundData.values())[0]['description'])

        assert_true(self.app_name2 == list(compoundData.values())[1]['name'])
        assert_true('Migrated from UDA.' == list(compoundData.values())[1]['description'])

    def deleteAppDefinition(self):
        self.step.genStep(
            "The new/updated application definition with type Compound is added/updated successfully on GMS.")
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)
        self.step.genStep(
                "Delete %s on GMS, id: %s." % (list(compoundData.values())[1]['name'], list(compoundData.values())[1]['id']))
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % list(compoundData.values())[1]['id'])

        self.step.genStep(
            "Delete %s on GMS, id: %s." % (list(compoundData.values())[0]['name'], list(compoundData.values())[0]['id']))
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % list(compoundData.values())[0]['id'])

    def test_upgrade_from_817_to_819_create_different_rules_with_ip_range_on_different_appliance(self):
        self.systemVxoaAppCompoundClassificationUpgradeTemp()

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
