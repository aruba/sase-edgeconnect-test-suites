import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *
import base64

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_yyy_ips_inline_preconfig
]
class TestYyyIPSInlineConfiguration(SystemVxoaIDSIPSTemp,TestCase):
    """
    Verify preconfig with IPS Inline.
    VXOA-XXXXX
    author: ddaneswari
    Steps:
        Add pre configuration to configure IPS Inline mode.
        Apply configuration to appliance.
        verify if its applied properly.
    """
    def init(self):
        self.profile_name = "preconfig_profile3"
        self.sp_name = self.drive_data["preconnfig_appliance"]
        sp_name = self.sp_name[0]
        self.preconfig_res = None
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['hostName'] == sp_name:
                self.app_info = [app['serial'].replace("-",''), app['id']]
                break
        self.step.genStep("Appliance details to apply preconfig: %s"%self.app_info)
        #preconfig data.
        pre_confg_data = f"""idsIpsConfig:
  mode: IPS-Inline
  profile: {self.profile_name}_S5"""
        #Need to decode the yaml data read from file.
        with open("temp.yaml", 'w') as fw:
            fw.write(pre_confg_data)
        with open("temp.yaml", "r") as file_des:
            encoded_string = "data:application/octet-stream;base64," + base64.b64encode(file_des.read().encode()).decode()
        with open("temp.yaml", 'w') as fw:
            fw.write(encoded_string)
        with open('temp.yaml', 'r') as f:
            self.configData = f.read().split(',')[1]

    def test_yyy_ips_inline_preconfig(self):
        self.create_signature_profile(self.profile_name)
        # data to post for precofiguration
        data = {
                "name": "test_yyy_ips_inline_preconfig",
                "serialNum": self.app_info[0], #should be appliance serial num
                "tag": "",
                "comment": "",
                "autoApply": False,
                "configData": self.configData
        }
        self.step.genStep("Post pre configuration data")
        self.preconfig_res = postGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION, data)
        self.step.genStep("Apply preconfiguration to already approved appliance")
        postGmsRestSession(GmsRestURL.GMS_PRECONFIGURATION_APPLY_TEMPLATE % (self.preconfig_res["id"], self.app_info[1]), {})
        self.step.genStep("Verify the status of preconfiguration after 5 sec:")
        time.sleep(5)
        status=getGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID % self.preconfig_res["id"])["completionstatus"]
        assert_true(status)

        #Verfy preconfig applied properly on ECV-C.
        self.verify_ids_ips_state(sps=self.sp_name, mode="ips_inline")
        self.verify_appliance_signature_profile(self.sp_name, self.profile_name)

    def clear_config(self):
        """
        Remove added pre config
        remove temp.yaml
        :return:
        """
        self.step.genStep("Remove temp.yaml file created")
        os.remove('temp.yaml')
        if self.preconfig_res:
            #Delete pre configuration.
            self.step.genStep("Remove added pre config")
            deleteGmsRestSession(GmsRestURL.GMS_APPLIANCE_PRECONFIGURATION_ID %self.preconfig_res["id"])
        self.apply_signature_profile_to_appliance(self.sp_name, "Default")
        self.delete_signature_profile(self.profile_name)