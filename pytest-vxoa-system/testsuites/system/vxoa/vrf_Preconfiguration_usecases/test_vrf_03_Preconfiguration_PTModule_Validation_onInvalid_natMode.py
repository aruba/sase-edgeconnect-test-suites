import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from ruamel.yaml import YAML

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_03_Preconfiguration_PTModule_Validation_onInvalid_natMode
]
class Testvrf03PreconfigurationPTModuleValidationonInvalidnatMode(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21179:Pre-configuration Feature for VRF
    natMode - Invalid in template file for tunnelConfiguration module,
    validating template should fail with error
    author: Natasha
    """

    def init(self):
        if self.beyond920:
            self.step.genStep("adding ikePrf and  ipsecSuiteB in yaml file for 9.2.0 template change")
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test2Ymal') as file:
                documents = yaml.load(file)
            for i,tunnels in enumerate(documents['tunnelConfiguration']['tunnels']):
                if tunnels['tunnelName'] == 'passthrough_tunnel_ipsec':
                    documents['tunnelConfiguration']['tunnels'][i]['ikeConfig']['ikePrf'] = 'auto'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['ipsecSuiteB'] = 'none'
                    documents['tunnelConfiguration']['tunnels'][i]['ipsecConfig']['enableIpSecArcWindow'] = 1024
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test2Ymal','w') as file:
                documents = yaml.dump(documents,file)
        self.step.genStep("Encode 'Test2Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile = 'Test2Ymal')


    def test_vrf_03_Preconfiguration_PTModule_Validation_onEmpty_natMode(self):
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

        self.step.genStep("Verify its a bad request with satus code:400")
        assert_equal(responce.status_code,400)

        assert_true("Tunnel - natMode is invalid: kkkk. Valid values are: [none, snat]".encode() in  responce.content)
