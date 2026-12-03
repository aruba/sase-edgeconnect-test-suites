import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import base64

pytestmark = [
    pytest.mark.VRF_Preconfigure,
    pytest.mark.test_vrf_23_hostname_preconfiguration_CFD_GMS_18677_TE812
]
class Testvrf23HostnamepreconfigurationCFDGMS18677TE812(SystemVxoaVrfPreconfigurationtemp,TestCase):
    """
    Jira ID: VXOA-60654
    CFD: GMS-18677
    TE-812: PreConfig - syntax validation does not check for invalid underscore in hostname
    author: gboga
    Feature: preconfiguration
    """

    def init(self):
        sp_name = self.drive_data["hostName"][0]
        self.step = StepGenerator(self.__class__.__doc__)
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == sp_name:
                self.app_info = [app['serial'].replace("-", ''), app['id']]
                break
        self.step.genStep("Appliance details to apply preconfig: %s" % self.app_info)
        self.app = ApMgmGlobals.getApplianceByIndex(sp_name)
        self.spsession = ApplianceSession(self.app)
        # preconfig data.
        pre_confg_data = """applianceInfo:
    softwareVersion:
    hostname: JENKINS_VXA"""
        # Need to decode the yaml data read from file.
        with open("temp.yaml", 'w') as fw:
            fw.write(pre_confg_data)
        with open("temp.yaml", "r") as file_des:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file_des.read().encode()).decode()
        with open("temp.yaml", 'w') as fw:
            fw.write(encoded_string)
        with open('temp.yaml', 'r') as f:
            self.configData = f.read().split(',')[1]

    def test_vrf_23_hostname_preconfiguration_CFD_GMS_18677_TE812(self):
        self.init()
        # data to post for precofiguration
        data = {
            "name": "CFD_auto_TE753",
            "serialNum": self.app_info[0],  # should be appliance serial num
            "tag": "",
            "comment": "",
            "autoApply": False,
            "configData": self.configData
        }

        self.step.genStep(" Validate Template for given appliance")
        responce = self.validateTemplate(GmsRestURL.GMS_PRECONFIGURATION_VALIDATION, data)

        self.step.genStep("Verify its a bad request with satus code:400")
        assert_equal(responce.status_code, 400)

        assert_true("Hostname contains invalid characters".encode() in responce.content)

    def tearDown(self):
        """
        Remove added pre config
        remove temp.yaml

        :return:
        """
        self.step.genStep("Remove temp.yaml file created")
        os.remove('temp.yaml')
