import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_13_IncorrectErrorResponsePreconfigurationforOSPFBlankValue
]
class Testvrf13IncorrectErrorResponsePreconfigurationforOSPFBlankValue(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21189:    
    GMS-19517 Incorrect error response in Preconfiguration for OSPF configuration script
    routerId is blank
    to be fix (Open Defect)
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test12Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test12Ymal')

    def test_vrf_13_IncorrectErrorResponsePreconfigurationforOSPFBlankValue(self):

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
        assert_equal(responce.status_code,400)
        assert_equal(responce.content, 'ospfSystemConfig - routerId must be a valid ipv4 address'.encode())

        # id = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, preconfigdata)
        # time.sleep(10)
        # self.preconfigId = id['id']
        # time.sleep(10)
        #
        # self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        # complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        # time.sleep(10)
        # assert_false(complitionStatus)
        #
        # self.appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        # self.nepks = ''
        #
        # self.step.genStep("Fetch NEPK ID for appliance to which Template is applied")
        # for appliance in self.appliances:
        #     if self.drive_data["hostName"][0] in appliance['hostName']:
        #         self.nepks = appliance['id']
        #
        # self.step.genStep("Apply Template created to appliance ecva")
        # id = postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfigId, self.nepks), {})
        # time.sleep(30)
        #
        # self.step.genStep("Verify the Template Status is not finished ('False') before applying to appliance")
        # complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        # time.sleep(10)
        # assert_true(complitionStatus)
        #
        # taskStatus = getGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_ID_APPLY % self.preconfigId)["result"]
        # result = ''
        # for status in taskStatus:
        #     if status['completionStatus'] == False:
        #         if 'Failed to apply tunnels: Error posting passthrough tunnels.' in status['result']:
        #             result = "Error Raised as expected"
        #
        # expRsult = 'Error Raised as expected'
        # assert_equal(result, expRsult)


    def tearDown(self):
        try:
            appliancePostByIndex('ospf/config/vrfs/%s/interfaces' % self.segId, {}, 'a')
            appliancePostByIndex('ospf/config/areas', {self.segId: {}}, 'a')
            self.org_ospf_config = copy.copy(ospf_config)
            ospf_config['enable'] = 'false'
            appliancePostByIndex('ospf/config/vrfs/%s/system' % self.segId, ospf_config, 'a')
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
