import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_17_Preconfiguration_verification_InvaliddnsDomain1_Forpppoe
]
class Testvrf17PreconfigurationverificationInvaliddnsDomain1Forpppoe(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21193:Pre-configuration Feature for VRF
    Validating dnsDomain1 - Invalid Value for PPPoE
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test16Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test16Ymal')

    def test_vrf_17_Preconfiguration_verification_InvaliddnsDomain1_Forpppoe(self):

        self.init()

        self.step.genStep("Create Template file in Orch.")
        preconfigdata = {
            "name": "Test1",
            "serialNum": self.drive_data["serialno"][0],
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }
        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION, preconfigdata)

        self.step.genStep("Verify its a  request with satus code:400")
        assert_equal(responce.status_code, 400)
        assert_equal(responce.content, 'PPPoE - Dns domain should be in x.x.x.x/x format - kkkkkk'.encode())

