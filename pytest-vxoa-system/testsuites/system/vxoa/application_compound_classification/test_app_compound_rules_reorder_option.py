import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_reorder_option
]
class TestAppCompoundRulesReorderOption(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41374: Test the reorder option for compound rules
    author: Roxanne
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][0]
        self.either_port = self.drive_data['port'][1]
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
        self.either_address_map = self.drive_data['address_map'][0]
        self.src_address_map = ""
        self.dst_address_map = ""

        self.either_geo = self.drive_data['geo_location'][0]
        self.src_geo = ""
        self.dst_geo = ""

        self.interface = self.drive_data['interface'][0]
        self.dscp = self.drive_data['dscp'][2]

        self.notes = 'verify reorder option in compound rule'

        self.confidence = 100

        self.oldId = self.app_id
        self.oldCompoundName = self.compound_name

    def __reorderRules(self):
        self.step.genStep("Reorder compound rules")
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_REORDER_POST, [self.app_id, self.oldId])

    def __createAnotherAppDefinition(self):
        self.app_id = 100
        self.compound_name = self.oldCompoundName + '2'
        self.createAppDefinition()

    def __verifyReordered(self):
        self.step.genStep("Verify priority in compound rules changes after reordered ")
        applianceCliToShell(self.spsessions[0])

        #10 | test2 | 100 | protocol:Hopopt, either_dns:*facebook.com
        #20 | test1 | 100 | protocol:Hopopt, vlan:any.native, either_port:34
        #30 | WiFiCalling | 100 | protocol:udp, either_port:4500, either_dns:*wo.vzwwo.com

        cmd = "cat %s" % self.compound_file
        response = self.spsessions[0].execute(cmd)
        lines = response.splitlines()
        rows = []
        for j in range(2):
            row = lines[j].split("|")
            rows.append(row[0:2])
        self.step.genInfo(rows)
        self.step.genStep(
            "Verify %s priority changes from %s to %s " % (self.compound_name, self.priority[1], self.priority[0]))
        assert_true(rows[0], [self.priority[0], self.compound_name])
        self.step.genStep(
            "Verify %s priority changes from %s to %s " % (self.oldCompoundName, self.priority[0], self.priority[1]))
        assert_true(rows[1], [self.priority[1], self.oldCompoundName])

        applianceShellToCli(self.spsessions[0])

    def deleteAppDefinition(self):
        self.step.genStep(
            "The new/updated application definition with type Compound is added/updated successfully on GMS.")
        compoundData = getGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_GET)
        self.step.genStep("Delete %s on GMS, id: %s." % (list(compoundData.values())[1]['name'], list(compoundData.values())[1]['id']))
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % list(compoundData.values())[1]['id'])

        self.step.genStep(
            "Delete %s on GMS, id: %s." % (list(compoundData.values())[0]['name'], list(compoundData.values())[0]['id']))
        deleteGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_DELETE % list(compoundData.values())[0]['id'])

    def test_app_compound_rules_reorder_option(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.__createAnotherAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.__reorderRules()
        self.__verifyReordered()