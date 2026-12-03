import pytest
import time
from ruamel.yaml import YAML


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_05_Preconfiguration_PTModule_ValidationAndApplicationONEMptyPreShareKey
]
class Testvrf05PreconfigurationPTModuleValidationAndApplicationONEMptyPreShareKey(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21181:Pre-configuration Feature for VRF
    GMS-19511:
    Pre share Key - Blank/NULL in template file, Apply template should fail with error
    author: Natasha
    """

    def init(self):
        if self.beyond920:
            yaml = YAML()
            self.step.genStep("adding ikePrf and  ipsecSuiteB in yaml file for 9.2.0 template change")
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test4Ymal') as file:
                documents = yaml.load(file)
            for i,tunnels in enumerate(documents['tunnelConfiguration']['tunnels']):
                if tunnels['tunnelName'] == 'passthrough_tunnel_ipsec':
                    documents['tunnelConfiguration']['tunnels'][i]['ikeConfig']['ikePrf'] = 'auto'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['ipsecSuiteB'] = 'none'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['enableIpSecArcWindow'] = 1024

            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test4Ymal','w') as file:
                documents = yaml.dump(documents,file)
        self.step.genStep("Encode 'Test4Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test4Ymal')


    def test_vrf_05_Preconfiguration_PTModule_ValidationAndApplicationONEMptyPreShareKey(self):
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
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION,preconfigdata)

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

        self.step.genStep("Verify the Template Status is fail ('False') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_false(complitionStatus)

        self.step.genStep("error raised on applying template on empty preshare key as per GMS-19511")
        taskStatus = getGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_ID_APPLY % self.preconfigId)["result"]
        result = ''
        for status in taskStatus:
            if status['completionStatus'] == False:
                if 'Failed to apply tunnels: Preshared Key must contain at least 8 characters:' in status['result']:
                    result = "Error Raised as expected"

        expRsult = "Error Raised as expected"
        assert_equal(result,expRsult)

        self.verifyPTcreatedByPreconfifg()

    def verifyPTcreatedByPreconfifg(self):
        self.step.genStep("Verify the PT created as per Template")
        count = 0
        self.pt_tunnel = []
        for wait in range(1,10):
            output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS % self.nepks)
            time.sleep(30)

            for pt in list(output.keys()):
                self.step.genStep("PT %s" % output[pt]['alias'])
                if output[pt]['sourceIpAddress']==self.drive_data['ecva-wan0'][0] and output[pt]['alias'] in \
                    ["passthrough_tunnel_ipsec","passthrough_tunnel_gre","passthrough_tunnel_no_encap"]:
                    self.pt_tunnel.append(pt)
                    count = count +1
                    time.sleep(10)
            if self.beyond920:
                if count == 3:
                    assert_true(False, "PT Tunnel created")
                assert_true(True, "PT Tunnel Not Found")
                return
            else:
                if count == 3:
                    assert_true(True, "PT Tunnel Found")
                    return
                assert_true(False, "PT Tunnel Not Found")

    def tearDown(self):
        try:
            self.step.genStep("Delete Template")
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)

            self.deletePassthroughTunnel(self.pt_tunnel)

            self.step.genInfo("Restore settings as part of Tear down process.")
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)