import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_10_Preconfiguration_verification_SegBgpSysASN_GMS_19513
]
class Testvrf10PreconfigurationverificationSegBgpSysASNGMS19513(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21186:Pre-configuration Feature for VRF
    Validating BGP configuration using Preconfiguration for module segmentBgpSystems
    Defect GMS-19513 is verified in this test case:
    GMS-19513:
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test9Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test9Ymal')

    def test_vrf_10_Preconfiguration_verification_SegBgpSysASN_GMS_19513(self):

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
        assert_equal(responce.content, "Autonomous System Number must be a number between 1 and 4294967295".encode())

