import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import appliancehelper

pytestmark = [
    pytest.mark.application_compound_classification_upgrade,
    pytest.mark.test_upgrade_from_817_to_819_single_rules_and_port_ranges,
    pytest.mark.skip()
]
class TestAppCompoundRulesUpgradeSingleRulesAndPortRanges819(SystemVxoaAppCompoundClassificationTemp, TestCase):
    """
    VXOA-41411: Create large number of UDAs on old version of appliance with single IP and range of IP address,
                with/without port number and ranges and see how it gets migrated
    author: Roxanne
    Bug: GMS-12808 Create UDA with simple ip protocol but merge to Compound rules when upgrade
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
        self.app_name1 = "udatest_singleprotocol"
        self.app_name2 = "udatest_singleport"
        self.app_name3 = "udatest_singleaddress1"
        self.app_name4 = "udatest_singleaddress2"
        self.app_name5 = "udatest_portranges"

        self.protocol1 = "255"
        self.protocol2 = "udp"
        self.port = "60"
        self.src_ip1 = (lab_credentials.get('ip_0013') + "/32")
        self.dst_ip1 = (lab_credentials.get('ip_0013') + "/32")
        self.src_ip2 = (lab_credentials.get('ip_0117') + "-222")
        self.dst_ip2 = (lab_credentials.get('ip_0117') + "-222")
        self.protocol = "tcp"
        self.port_range = "80-90"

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
                              "proto": self.protocol1,
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1010":
                             {"self": 1010,
                              "name": self.app_name2,
                              "proto": self.protocol2,
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": self.port,
                              "dst_port_range": "0"},
                         "1011":
                             {"self": 1011,
                              "name": self.app_name2,
                              "proto": self.protocol2,
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": self.port},
                         "1020":
                             {"self": 1020,
                              "name": self.app_name3,
                              "proto": "ip",
                              "src_ip_range": self.src_ip1,
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1030":
                             {"self": 1030,
                              "name": self.app_name3,
                              "proto": "ip",
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": self.dst_ip1,
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1040":
                             {"self": 1040,
                              "name": self.app_name4,
                              "proto": "ip",
                              "src_ip_range": self.src_ip2,
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1050":
                             {"self": 1050,
                              "name": self.app_name4,
                              "proto": "ip",
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": self.dst_ip2,
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": "0"},
                         "1060":
                             {"self": 1060,
                              "name": self.app_name5,
                              "proto": self.protocol,
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": self.port_range,
                              "dst_port_range": "0"},
                         "1061":
                             {"self": 1061,
                              "name": self.app_name5,
                              "proto": self.protocol,
                              "src_ip_range": ("0.0.0.0/0"),
                              "dst_ip_range": ("0.0.0.0/0"),
                              "dscp": "any",
                              "vlan": "any",
                              "ipver": "ipv4",
                              "src_port_range": "0",
                              "dst_port_range": self.port_range},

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
        resourceKey = "?resourceKey=userDefined"
        port_protoData = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET % resourceKey)
        addressData = getGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_GET % resourceKey)
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)

        self.step.genInfo("port_protoData: %s" % port_protoData)
        self.step.genInfo("addressData: %s" % addressData)
        self.step.genInfo("compoundData: %s" % compoundData)

        # single rules: migrate into Port/Protocol/Address Map
        # port ranges: migrate into Compound
        # self.app_name1 -> protocol
        # self.app_name2 -> port
        # self.app_name3 -> address map
        # self.app_name4 -> address map
        # self.app_name5 -> Compound
        self.step.genStep("Verify %s migrated into Protocol" % self.app_name1)
        assert_true(self.app_name1 in [list(port_protoData.values())[0][0]['name'], list(port_protoData.values())[1][0]['name']])
        assert_true('Migrated from UDA.' in [list(port_protoData.values())[0][0]['description'], list(port_protoData.values())[1][0]['description']])

        self.step.genStep("Verify %s migrated into Port" % self.app_name2)
        assert_true(self.app_name2 in [list(port_protoData.values())[0][0]['name'], list(port_protoData.values())[1][0]['name']])
        assert_true('Migrated from UDA.' in [list(port_protoData.values())[0][0]['description'], list(port_protoData.values())[1][0]['description']])

        self.step.genStep("Verify %s and %s migrated into Address Map" % (self.app_name3, self.app_name4))
        assert_true(self.app_name3 == list(addressData.values())[0]['name'])
        assert_true(self.app_name4 == list(addressData.values())[1]['name'])
        assert_true('Migrated from UDA.' == list(addressData.values())[0]['description']
                    == list(addressData.values())[1]['description'])

        self.step.genStep("Verify %s migrated into Compound" % self.app_name5)
        assert_true(self.app_name5 == list(compoundData.values())[0]['name'])
        assert_true('Migrated from UDA.' == list(compoundData.values())[0]['description'])

    def deleteAppDefinition(self):
        resourceKey = "?resourceKey=userDefined"
        port_protoData = getGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_GET % resourceKey)
        addressData = getGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_GET % resourceKey)
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)

        self.step.genInfo("port_protoData: %s" % port_protoData)
        self.step.genInfo("addressData: %s" % addressData)
        self.step.genInfo("compoundData: %s" % compoundData)

        self.step.genStep("Delete port/protocol data on GMS.")
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (
            list(port_protoData.values())[1][0]['port'], list(port_protoData.values())[1][0]['protocol']))
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_PORT_PROTOCOL_CONFIG % (
            list(port_protoData.values())[0][0]['port'], list(port_protoData.values())[0][0]['protocol']))

        self.step.genStep("Delete address map data on GMS.")
        if "result" not in dict(addressData):
            for i in range(dict(addressData).__len__()):
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_ADDRESS_MAP_POST %
                                     (list(addressData.values())[i]['ip_start'], list(addressData.values())[i]['ip_end']))

        self.step.genStep("Delete compound data on GMS.")
        if compoundData != {}:
            count = dict(compoundData).__len__()
            for i in range(count):
                deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % list(compoundData.values())[count-(i+1)]['id'])

    def test_upgrade_from_817_to_819_single_rules_and_port_ranges(self):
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






