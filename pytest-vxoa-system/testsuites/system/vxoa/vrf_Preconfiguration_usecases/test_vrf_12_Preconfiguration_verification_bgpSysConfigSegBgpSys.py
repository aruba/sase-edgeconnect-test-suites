import pytest
import sys
import time


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_12_Preconfiguration_verification_bgpSysConfigSegBgpSys
]
class Testvrf12PreconfigurationverificationbgpSysConfigSegBgpSys(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21188:Pre-configuration Feature for VRF
    bgpSystemConfig and segmentBgpSystems:
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test11Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test11Ymal')

    def test_vrf_12_Preconfiguration_verification_bgpSysConfigSegBgpSys(self):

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
        assert_equal(responce.status_code, 200)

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

        self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("Validate BGP in appliance")
        preconfigBGP = self.GetBGP(self.sp1,'Default')
        assert_equal(preconfigBGP["rtr_id"],self.drive_data["bgpRtrId"][0])
        assert_true(preconfigBGP["enable"])

        BGPneighborCount = 0
        for neighbor in preconfigBGP['neighbor']:
            if preconfigBGP['neighbor'][neighbor]['self'] == self.drive_data["bgpNeighbor"][0] and preconfigBGP['neighbor'][neighbor]['lcl_interface']== self.drive_data["interface"][0] :
                BGPneighborCount= BGPneighborCount+1
            if preconfigBGP['neighbor'][neighbor]['self'] == self.drive_data["bgpNeighbor"][1] and preconfigBGP['neighbor'][neighbor]['lcl_interface'] == self.drive_data["interface"][1]:
                    BGPneighborCount= BGPneighborCount+1
        assert_equal(BGPneighborCount, 2)

        self.step.genStep("Delete BGP in appliance and Disable BGP")
        assert_true(self.DeleteBGPNeighbor(self.sp1,self.drive_data["bgpNeighbor"][0]))
        assert_true(self.DeleteBGPNeighbor(self.sp1, self.drive_data["bgpNeighbor"][1]))

        preconfigBGP = self.GetBGP(self.sp1,'Default')
        preconfigBGP["enable"] = False
        appliancePostBySp('bgp/config/system', preconfigBGP, self.sp1)

        self.step.genStep("Delete preconfig Template")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
