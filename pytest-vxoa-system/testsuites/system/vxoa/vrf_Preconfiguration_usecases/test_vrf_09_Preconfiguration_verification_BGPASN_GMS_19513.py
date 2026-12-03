import pytest
import sys
import time


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_09_Preconfiguration_verification_BGPASN_GMS_19513
]
class Testvrf09PreconfigurationverificationBGPASNGMS19513(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21185:Pre-configuration Feature for VRF
    Validating BGP configuration using Preconfiguration
    Defect GMS-19513 is verified in this test case:
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test8Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test8Ymal')

    def test_vrf_09_Preconfiguration_verification_BGPASN_GMS_19513(self):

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

        self.step.genStep("Verify its a  request with satus code:200")
        assert_equal(responce.status_code, 400)
        assert_equal(responce.content, "Autonomous System Number must be a number between 1 and 4294967295".encode())

