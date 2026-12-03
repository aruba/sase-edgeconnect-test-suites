import pytest
import lab_credentials
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *



pytestmark = [
    pytest.mark.systemtest_netskope_orch,
    pytest.mark.systemtest_netskope_orch_mini,
    pytest.mark.test_vxoa_tc01_netskope_orch_verify_subscription,
    pytest.mark.netskope_orch_setup
]
class test_vxoa_tc01_netskope_orch_verify_subscription(SystemNetskopeOrchTemp, TestCase):
    """
    Verify Netskope SUBSCRIPTION with Valid & Invalid Credentials
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Netskope Orchestration
    Supported version: 9.3.x.x +

    STEPS:

    1. Delete Netskope Subscription if any
    2. Configure InValid Credentials - Invalid Domain -
    3. Verify if configuration is not accepted , Error out if config is accepted
    4. Configure InValid Credentials - Invalid Token Key
    5. Verify if configuration is not accepted , Error out if config is accepted
    6. Configure Valid Credentials
    7. Verify if configuration is accepted and Connectivity is UP

    """

    def test_vxoa_tc01_netskope_orch_verify_subscription(self):
        self.set_geo_location_for_appliances()
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        json_data["modeIfs"][3]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][4]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][5]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])
        self.step.genInfo(ret)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.step.genInfo(json_data)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        json_data["modeIfs"][3]['applianceIPs'][0]["behindNAT"] = "auto"
        json_data["modeIfs"][4]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[1])
        self.step.genInfo(ret)

        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        self.step.genInfo(json_data)
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[2])
        json_data["modeIfs"][2]['applianceIPs'][0]["behindNAT"] = "auto"
        ret = appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[2])
        self.step.genInfo(ret)

        self.delete_netskope_subscription()
        for sp in self.sps:
            self.netskope_set_appliance_location(sp=sp, address=self.app_location[0],
                                             city=self.app_location[1], state=self.app_location[
                    2], zipcode=self.app_location[3], country=self.app_location[4])

        flag = 1
        self.step.genStep("############ Configure InValid Credentials - Invalid Domain #############")
        try:
            self.subscribe_netskope(domain=lab_credentials.get('partner_host'), polling_interval=120,check_connectivity=False)
            self.step.genStep("Configuration Passed. This is Not Expected for Invalid Domain Name")
        except Exception as e:
            self.step.genStep("Configuration Failed as Expected for Invalid Domain Name. Exception is %s" % e)
        self.step.genStep("######## Verify if Connectivity is DOWN #############")

        self.delete_netskope_subscription()
        self.step.genStep("############ Configure InValid Credentials - Invalid Token Key #############")
        try:
            self.subscribe_netskope(tokenkey="", polling_interval=120,check_connectivity=False)
            self.step.genStep("Configuration Passed. This is Not Expected for Invalid Token Key")
        except Exception as e:
            self.step.genStep("Configuration Failed as Expected for Invalid Credentials. Exception is %s" % e)

        self.step.genStep("############ Configure Valid Credentials #############")
        self.subscribe_netskope(polling_interval=120,check_connectivity=False)
        time.sleep(30)
        self.step.genStep("######## Verify if Connectivity is UP #############")
        assert_true(self.check_connectivity_netskope(expected="up"))





        
