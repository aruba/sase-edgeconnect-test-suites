import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_in_app_groups
]
class TestAppCompoundRulesInAppGroups(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41375: Use the compound rule in application groups and check if its working
    author: Roxanne
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][0]
        self.src_port = ""
        self.dst_port = ""

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = ""
        self.src_ip =(lab_credentials.get('ip_0684') + "/32")
        self.dst_ip = self.drive_data['ip'][0]

        # domain: use * in the beginning or end to match everything
        self.either_dns = self.drive_data['domain'][0]
        self.src_dns = ""
        self.dst_dns = ""

        # service
        #self.either_address_map = self.drive_data['address_map'][0]
        self.either_address_map = ""
        self.src_address_map = ""
        self.dst_address_map = ""

        #self.either_geo = self.drive_data['geo_location'][0]
        self.either_geo = ""
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = ""
        self.dscp = ""

        self.notes = 'verify the compound rule in application groups'

        self.confidence = 100
        self.policy = 'Route'
        self.app_group_name = "test_group"

    def configPolicy(self):
        self.createAppGroups()
        self.verifyAppGroupOnAppliance()
        self.configRoutePolicy()

    def createAppGroups(self):
        self.step.genStep("Add new application group on GMS.")
        appTagsBody = {
            self.app_group_name: {
                "apps": [self.compound_name],
                "parentGroup": [""]
            }
        }
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION_POST, appTagsBody)
        time.sleep(150)

    def verifyAppGroupOnAppliance(self, loop=10):
        self.step.genStep("Verify application group is applied to the appliance.")
        applianceCliToShell(self.spsessions[0])
        group_file = "/var/opt/tms/appGroups/appGroupMapping"
        cmd = "grep '%s' %s" % (self.app_group_name, group_file)
        flag = False
        for i in range(loop):
            response = self.spsessions[0].execute(cmd)
            if response != "":
                flag = True
                break
            else:
                time.sleep(loop)

        applianceShellToCli(self.spsessions[0])
        assert_true(flag)

    def verifyPingFlow(self, exp_application, exp_priority='10'):
        """
        Verify flow application is correctly by checking flow details.
        "Priority in Map", "Application"
        :param exp_application:
        :param exp_priority:
        :return:
        """
        details = self.getFlowDetailRest(self.tga['datapath_ip'], self.drive_data['ip'][2], '0', self.compound_name,
                                         self.sps[0])
        act_application = details['General']['Route']['Application']
        self.step.genInfo("Verify flow details-Application: Actual: %s, Expected: %s." % (
            act_application, exp_application))
        assert_equal(act_application, exp_application)

        act_appGroup = details['General']['Route']['Application Group']
        self.step.genInfo("Verify flow details-Application: Actual: %s, Expected: %s." % (
            act_appGroup, self.app_group_name))
        assert_equal(act_appGroup, self.app_group_name)

        act_priority = details['General'][self.policy]['Priority in Map']
        self.step.genInfo("Verify flow details-Priority in Map: Actual: %s, Expected: %s." % (
            act_priority, exp_priority))
        assert_equal(act_priority, exp_priority)

    def after(self):
        self.step.genStep('Delete route policy')
        deleteRoutePolicies(self.spsessions[0])
        self.__deleteAppGroups()

    def __deleteAppGroups(self):
        self.step.genStep("Delete the new application definition on GMS.")
        resource_key = "?resourceKey=userdefined"
        postGmsRestSession(GmsRestURL.APP_GROUPS_TAGS_USER_DEFINITION % resource_key, {})

    def test_app_compound_rules_in_app_groups(self):
        self.systemVxoaAppCompoundClassificationNoChangeAppTemp()
