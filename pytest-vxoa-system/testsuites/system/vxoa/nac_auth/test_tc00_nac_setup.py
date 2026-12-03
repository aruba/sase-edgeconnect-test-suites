import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import clearpass_helper

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_mac_auth,
    pytest.mark.nac_dot1x_auth,
    pytest.mark.test_tc00_nac_setup
]
class TestTC00NACSetup(SystemVxoaNACAuthTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-76751: Setup script to configure pre-requisites for NAC feature testcases.
    author: rbaranwal
    Test Steps:
        1.Add enforcement profiles on clearpass server
        2.Add enforcement policies on clearpass server
        3.Add services on clearpass server
        4.Add 'Default' BIO to orchestrator for auth requests to reach clearpass server
        5. Apply BIO to appliances
        6. Add dest server route on appliance
    Topology:

    Supported VXOA version: 9.5.4+
    Feature: NAC Authentication
    Keyword: NAC Authentication
    Category/Group: NAC Authentication
    """
    def init(self):
        pass

    def test_tc00_nac_setup(self):
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/"
        self.cppm.cppm_parse_file_add_enf_profile(file_path + "/" + self.clearpass_enforcement_default_profile_file,
                                                  "RADIUS")
        self.cppm.cppm_parse_file_add_enf_profile(file_path + "/" + self.clearpass_enforcement_dot1x_profile_file,
                                                  "RADIUS")
        self.cppm.cppm_parse_file_add_enf_profile(file_path + "/" + self.clearpass_enforcement_engineering_profile_file,
                                                  "RADIUS")
        self.cppm.cppm_parse_file_add_enf_policy(file_path + "/" + self.clearpass_enforcement_policy_dot1x_auth_file)
        self.cppm.cppm_parse_file_add_enf_policy(file_path + "/" + self.clearpass_enforcement_policy_mac_auth_file)
        self.cppm.cppm_parse_file_add_service(file_path + "/" + self.clearpass_service_mac_auth_file,
                                              "802.1X Wireless", position=7)
        self.cppm.cppm_parse_file_add_service(file_path + "/" + self.clearpass_service_dot1x_auth_file,
                                              "802.1X Wireless", position=8)
        self.step.genStep("Add BIO to Orchestrator")
        BIOdetail = {'name': "Default",
                       'wanPorts': {"primary": ['1'], "backup":[]},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       "internetPolicy": {
                           "policyList": ["local_breakout"],"localBreakout": {
                               "primary": ["2"],
                               "backup": []
                           }
                       },
                       'match': {
                           "overlayAcl": "{\"data\":{\"Overlay_Default\":{\"entry\":{\"1010\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIOdetail)
        self.step.genStep("Applying BIO to Appliances")
        self.applyBIO(BIO="Default", sps=[self.sps[0], self.sps[2]])
        self.step.genStep("Add dest server route on Appliance")
        self.add_route_vrf(sps=[self.sps[2]], prefix=(lab_credentials.get('ip_1162') + "/24"), nexthop=(lab_credentials.get('ip_0966')), interface="lan0", metric=50,
                           dir="ANY")
    def tearDown(self):
        self.step.genStep("skipped teardown for setup file.")


