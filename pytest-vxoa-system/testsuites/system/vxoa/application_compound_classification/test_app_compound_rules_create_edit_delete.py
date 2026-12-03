import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_create_edit_delete
]
class TestAppCompoundRulesCreateEditDelete(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41388: Verify the rules created/edited/deleted on orchestartor are pushed on appliance
    author: Roxanne
    """

    def init(self):
        self.protocol = self.drive_data['protocol'][3]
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
        self.dscp = self.drive_data['dscp'][1]

        self.notes = 'Verify the rules created/edited/deleted on orchestartor are pushed on appliance'

        self.confidence = 1

    def changeAppDefinition(self):
        self.step.genStep("Change the new application definition with type Compound.")
        self.compound_name = self.compound_name + "_change"
        self.protocol = self.drive_data['protocol'][2]
        self.either_port = ""
        self.src_port = self.drive_data['port'][2]
        self.dst_port = self.drive_data['port'][3]

        # ip/subnet <redacted-ip>/32 or <redacted-ip>-220
        self.either_ip = ""
        self.src_ip = self.drive_data['ip'][1]
        self.dst_ip = self.drive_data['ip'][3]

        # domain: use * in the beginning or end to match everything
        self.either_dns = ""
        self.src_dns = self.drive_data['domain'][0]
        self.dst_dns = self.drive_data['domain'][2]

        # service
        self.either_address_map = ""
        self.src_address_map = self.drive_data['address_map'][0]
        self.dst_address_map = self.drive_data['address_map'][1]

        self.either_geo = ""
        self.src_geo = self.drive_data['geo_location'][0]
        self.dst_geo = self.drive_data['geo_location'][1]

        self.interface = self.drive_data['interface'][1]
        self.dscp = self.drive_data['dscp'][2]

        self.notes = 'Change compound rules on orchestartor'

        self.confidence = 55

        compoundConfig = {
            "id": self.app_id,
            "name": self.compound_name,
            "confidence": self.confidence,
            "description": self.notes,
            "protocol": self.protocol,
            "dst_port": self.dst_port,
            "src_port": self.src_port,
            "either_port": self.either_port,
            "src_ip": self.src_ip,
            "dst_ip": self.dst_ip,
            "either_ip": self.either_ip,
            "src_dns": self.src_dns,
            "dst_dns": self.dst_dns,
            "either_dns": self.either_dns,
            "src_service": self.src_address_map,
            "dst_service": self.dst_address_map,
            "either_service": self.either_address_map,
            "src_geo": self.src_geo,
            "dst_geo": self.dst_geo,
            "either_geo": self.either_geo,
            "vlan": self.interface,
            "dscp": self.dscp,
            "disabled": False
        }
        postGmsRestSession(GmsRestURL.APP_DEFINITION_COMPOUND_POST % self.app_id, compoundConfig)
        self.step.genInfo("Change compound rules: %s" % compoundConfig)

    def test_app_compound_rules_create_edit_delete(self):
        self.createAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.changeAppDefinition()
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

        self.deleteAppDefinition()
        self.verifyAppDefinitionOnGMS(exist=False)
        self.verifyAppDefinitionOnAppliance(exist=False)