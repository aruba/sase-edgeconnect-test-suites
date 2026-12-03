import pytest
import yaml
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from ruamel.yaml import YAML

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_08_Preconfiguration_verification_GMS_19512
]
class Testvrf08PreconfigurationverificationGMS19512(SystemVxoaVrfPreconfigurationtemp,TestCase):

    """
    GMS-21184:Pre-configuration Feature for VRF
    GMS-19512:
    Incorrect interface getting selected when configuring routes via Pre-configuration
    author: Natasha
    """


    def init(self):
        self.step.genStep("Encode 'Test7Ymal' template file with Identifier Value as blank")

        self.step.genStep("Fetch Seg ID for RED segment")
        seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        self.DefsegId = int(seg.split('(')[1].replace(")", ""))

        if self.beyond960:
            yaml = YAML()
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test7Ymal') as file:
                documents = yaml.load(file)
            for i in range(len(documents['localRoutes']['routes'])):
                documents['localRoutes']['routes'][i].update({'routeLabel': 'Internet'})
            with open(r'testsuites/system/vxoa/vrf_Preconfiguration_usecases/Test7Ymal', 'w') as file:
                documents = yaml.dump(documents, file)
        self.step.genStep("Encode 'Test7Ymal' template file with natMode as invalid string")
        self.encodeConfigdata(tempFile='Test7Ymal')


    def test_vrf_08_Preconfiguration_verification_GMS_19512(self):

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

        self.step.genStep("Verify the Template Status is finished ('True') after applying to appliance")
        complitionStatus = getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)["completionstatus"]
        time.sleep(10)
        assert_true(complitionStatus)

        taskStatus = getGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_ID_APPLY % self.preconfigId)["result"]
        for status in taskStatus:
            assert_true(status['completionStatus'])

        self.step.genStep("Verify static route added via Template ")
        self.step.genStep("Fetch static route of EVCA from rest api")
        routes = getGmsRestSession(GmsRestURL.SUBNETS_FALSE % self.nepks)

        self.step.genStep("Fetch route from Test7Ymal to compare")
        foundRoute = 0
        with open("testsuites/system/vxoa/vrf_Preconfiguration_usecases/%s" % 'Test7Ymal') as parameters:
            parsed_yaml_file = yaml.safe_load(parameters)
        countRoute = len(parsed_yaml_file['localRoutes']['routes'])

        for route in parsed_yaml_file['localRoutes']['routes']:
            for restRoute in routes['subnets']['entries']:
                if 'config' in restRoute:
                    if route['routeIpSubnet'] in restRoute['config']['prefix']:
                        if route['comment'] == None:
                            assert_equal('',restRoute['config']['comment'])
                        else:
                            assert_equal(route['comment'], restRoute['config']['comment'])
                        if route['interfaceName'] == None:
                            assert_equal('default',restRoute['config']['ifName'])
                        else:
                            assert_equal(route['interfaceName'], restRoute['config']['ifName'])
                        assert_equal(route['metric'],restRoute['config']['metric'])
                        if route['nextHop'] == None:
                            assert_equal('0.0.0.0', restRoute['config']['nextHop'])
                        else:
                            assert_equal(route['nextHop'], restRoute['config']['nextHop'])
                        assert_equal(route['tag'], restRoute['config']['tag'])
                        foundRoute = foundRoute+1

                        self.step.genStep("Delete static route %s" %route['routeIpSubnet'])
                        url = "subnets3/configured/vrfs/" + str(self.DefsegId)
                        post_data = {"prefix": {}}
                        appliancePostBySp(url, post_data, self.sp1)

        assert_equal(foundRoute,countRoute)
        self.step.genStep("Delete pre-config file")
        deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfigId)
