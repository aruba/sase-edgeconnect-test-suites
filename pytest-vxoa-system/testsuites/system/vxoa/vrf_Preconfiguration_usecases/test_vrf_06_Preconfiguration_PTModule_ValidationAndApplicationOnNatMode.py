import pytest
import sys
import time
from ruamel.yaml import YAML


from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_06_Preconfiguration_PTModule_ValidationAndApplicationOnNatMode
]
class Testvrf06PreconfigurationPTModuleValidationAndApplicationOnNatMode(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21182:Pre-configuration Feature for VRF
    GMS-19511:
    natMode - Blank/NULL in template file, Apply template should fail with error
    author: Natasha
    """

    def init(self):
        if self.beyond920:
            self.step.genStep("adding ikePrf and  ipsecSuiteB in yaml file for 9.2.0 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test5Ymal') as file:
                documents = yaml.load(file)
            for i,tunnels in enumerate(documents['tunnelConfiguration']['tunnels']):
                if tunnels['tunnelName'] == 'passthrough_tunnel_ipsec':
                    documents['tunnelConfiguration']['tunnels'][i]['ikeConfig']['ikePrf'] = 'auto'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['ipsecSuiteB'] = 'none'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['enableIpSecArcWindow'] = 1024

            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test5Ymal','w') as file:
                documents = yaml.dump(documents,file)

        self.step.genStep("Encode 'Test5Ymal' template file with Identifier Value as blank")
        self.encodeConfigdata(tempFile = 'Test5Ymal')


    def test_vrf_06_Preconfiguration_PTModule_ValidationAndApplicationOnNatMode(self):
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

        self.step.genStep("Verify the Template Status is finished ('True') on applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        self.step.genStep("No error raised on applying template on empty NatMode key as per GMS-19511")
        taskStatus = getGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_ID_APPLY % self.preconfigId)["result"]
        result = ''
        for status in taskStatus:
            if status['completionStatus'] == False:
                if 'Failed to apply tunnels: Error posting passthrough tunnels.' in status['result']:
                    result = "Error Raised"

        expRsult = ''
        assert_equal(result,expRsult)

        self.step.genStep("Passthrough Tunnel created")
        count = 0
        pt_tunnel = []
        time.sleep(60)
        output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PASSTHROUGH_TUNNELS % self.nepks)

        for pt in list(output.keys()):
            if output[pt]['sourceIpAddress']==self.drive_data['ecva-wan0'][0] and output[pt]['alias'] in \
                    ["passthrough_tunnel_ipsec","passthrough_tunnel_gre","passthrough_tunnel_no_encap"]:
                pt_tunnel.append(pt)
                count = count +1

        assert_equal(count, 3)

        self.step.genStep("Delete PassThrough Tunnel if created")
        self.deletePassthroughTunnel(pt_tunnel)

        self.step.genStep("Delete Template")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
