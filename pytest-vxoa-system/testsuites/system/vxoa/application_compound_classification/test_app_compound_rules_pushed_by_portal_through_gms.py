import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_pushed_by_portal_through_gms
]
class TestAppCompoundRulesOnPortal(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41392: Verify the compound rules pushed by portal through orchestartor
    VXOA-41401: Verify that the rules added on portal matches with data on orch and appliance
    VXOA-41400: Check the API on portal for compound classification and info
    author: Roxanne
    """

    def getCompoundRulesOnPortal(self):
        self.step.genStep("Get compound rules on Portal")
        compound_data = getGmsRestSession(GmsRestURL.SPPORTAL_COMPOUND_CLASSIFICATION)
        self.step.genInfo("Compound data: %s" % compound_data)
        compound_info = getGmsRestSession(GmsRestURL.SPPORTAL_COMPOUND_CLASSIFICATION_INFO)
        self.step.genInfo("Compound info: %s" % compound_info)
        compound_data = list(compound_data.values())[0]
        self.app_id = compound_data['id']
        self.compound_name = compound_data['name']
        self.confidence = compound_data["confidence"]
        self.notes = compound_data["description"]
        self.protocol = compound_data["protocol"]
        self.either_port = compound_data["protocol"]
        self.src_port = compound_data["src_port"]
        self.dst_port = compound_data["dst_port"]
        self.either_ip = compound_data["either_ip"]
        self.src_ip = compound_data["src_ip"]
        self.dst_ip = compound_data["dst_ip"]
        self.either_dns = compound_data["either_dns"]
        self.src_dns = compound_data["src_dns"]
        self.dst_dns = compound_data["dst_dns"]
        self.either_address_map = compound_data["either_service"]
        self.src_address_map = compound_data["src_service"]
        self.dst_address_map = compound_data["dst_service"]
        self.either_geo = compound_data["either_geo"]
        self.src_geo = compound_data["src_geo"]
        self.dst_geo = compound_data["dst_geo"]
        self.interface = compound_data["vlan"]
        self.dscp = compound_data["dscp"]

    def test_app_compound_rules_pushed_by_portal_through_gms(self):
        self.getCompoundRulesOnPortal()
        self.disableAppDefinition()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.disableAppDefinition(False)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
