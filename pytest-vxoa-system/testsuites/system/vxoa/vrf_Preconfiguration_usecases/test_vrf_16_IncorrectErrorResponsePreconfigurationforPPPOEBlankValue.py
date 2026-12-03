import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_16_IncorrectErrorResponsePreconfigurationforPPPOEBlankValue
]
class Testvrf16IncorrectErrorResponsePreconfigurationforPPPOEBlankValue(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21192
    Validating dnsDomain1 - Blank Value for PPPoE
    (Verifying defect GMS-19518)
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test15Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test15Ymal')

    def test_vrf_16_IncorrectErrorResponsePreconfigurationforPPPOEBlankValue(self):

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
        assert_equal(responce.status_code,200)
        id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        time.sleep(10)
        self.preconfigId = id['id']
        time.sleep(10)

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        self.nepks = ''

        self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        for appliance in self.appliances:
            if self.drive_data["hostName"][0] in appliance['hostName']:
                self.nepks = appliance['id']

        self.step.genStep("Apply Template created to appliance ecva")
        id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        time.sleep(30)

        self.step.genStep("Verify the Template Status is  finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("Validating PPPoE created")
        rest_default_data = applianceGet(RestURL.PPPOE_CONFIG)
        rest_data = [[rest_default_data["ppp0"]["self"],rest_default_data["ppp0"]["ETH"],rest_default_data["ppp1"]["self"], rest_default_data["ppp1"]["ETH"]]]
        exp_data = [["ppp0","wan0","ppp1","wan1"]]
        assert_equal(rest_data, exp_data)

        self.step.genStep("Deleting PPPoE created and Preconfig")
        applianceRestDelete(RestURL.PPPOE_DELETE % "ppp0")
        applianceRestDelete(RestURL.PPPOE_DELETE % "ppp1")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)



