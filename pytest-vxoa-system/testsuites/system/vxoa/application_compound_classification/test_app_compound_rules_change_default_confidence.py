import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.application_compound_classification,
    pytest.mark.test_app_compound_rules_change_default_confidence
]
class TestAppCompoundRulesChangeDefaultConfidence(SystemVxoaAppCompoundClassificationTemp,TestCase):
    """
    VXOA-41371: Change the default confidence for compound rules and verify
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
        self.confidence_default = self.confidence

    def changeAppDefinitionConfidence(self, confidence=100):
        self.step.genStep("Change default confidence.")
        self.notes = 'change compound rules confidence'
        self.confidence = confidence

        compoundConfig = {
            "id": self.app_id,
            "name": self.compound_name,
            "confidence": confidence,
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
        self.step.genInfo("Change compound rules: confidence: %s " % confidence)
        time.sleep(5)

    def test_app_compound_rules_change_default_confidence(self):
        self.getCompoundRulesOnPortal()
        #assert_equal(self.confidence, 100)
        # change default confidence 100 to 0
        self.changeAppDefinitionConfidence(1)
        self.verifyAppDefinitionOnGMS()
        self.verifyAppDefinitionOnAppliance()

    def tearDown(self):
        try:
            self.step.genStep('Restore all settings.')
            self.changeAppDefinitionConfidence(self.confidence_default)
            clearAllTgInfos(self.tgs_info)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
