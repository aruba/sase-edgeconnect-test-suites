import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_14_Preconfiguration_verification_InvalidRouterId_ForOspfSystemConfig
]
class Testvrf14PreconfigurationverificationInvalidRouterIdForOspfSystemConfig(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21190:Pre-configuration Feature for VRF
    Invalid RouterId for OspfSystemConfig
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test13Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test13Ymal')

    def test_vrf_14_Preconfiguration_verification_InvalidRouterId_ForOspfSystemConfig(self):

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
        assert_equal(responce.content, 'ospfSystemConfig - routerId must be a valid ipv4 address'.encode())

