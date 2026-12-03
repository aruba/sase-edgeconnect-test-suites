import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc10_azure_update_resources
]
class test_gms_tc10_azure_update_resources(SystemAzureLCTemp, TestCase):
    """
    Update Azure Network Manager resources & Verifying Azure NM Resource Rule update
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1.Get vEC NEPK and hostname
    2.Update Azure NM Resource Rule with new VNet
    3.Verify Azure NM Resource Rule update

    """

    def test_gms_tc10_azure_update_resources(self):
        self.step.genStep("############### Starting Test Case: %s ################" % self._testMethodName)

        self.step.genStep(" ############ Get vEC NEPK and hostname ###########")
        azure_vEC_nepk = ""
        azure_vEC_hostname = ""

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break

        vnet_name = "sp-automated-"+self.azure_vedge_connect_name+"-vn"

        azureVnet1 = "/subscriptions/" + self.azure_subscriptionId + "/resourceGroups/" + self.azure_resource_group + "/providers/Microsoft.Network/virtualNetworks/" + vnet_name
        azureVirtualNetworkName = "sp-automated-"+self.name+"-vn"

        self.step.genStep("############## Update Azure NM Resource Rule with new VNet ######################")
        data = [{
            "id":1,
            "ruleName":self.azure_nm_rule_name,
            "appliance":{
                "nePk":[
                    azure_vEC_nepk
                ],
                "group":[

                ],
                "region":[

                ],
                "all":False
            },
            "azureResourceGroup":self.azure_resource_group,
            "azureRegion":self.azure_region,
            "azureVirtualNetwork":"",
            "applianceStr":azure_vEC_hostname,
            "azureVnet":azureVnet1,
            "azureVirtualNetworkName":azureVirtualNetworkName
        }
        ]

        postGmsRestSession(GmsRestURL.AZURE_NM_CREATE_RESOURCE_RULE,data)

        time.sleep(10)
        self.step.genStep("############## Verifying Azure NM Resource Rule update ######################")

        output = getGmsRestSession(GmsRestURL.AZURE_NM_CREATE_RESOURCE_RULE)
        self.step.genInfo(" Verifying Azure NM Resource Rule details : %s " % output)
        assert_true(output is not None, "Failed to get Azure NM Resource Rule details")

        for rule in output:
            if rule['ruleName'] == self.azure_nm_rule_name:
                assert_equal(rule['azureVnet'], azureVnet1,
                             "Failed to update Azure NM Resource Rule with new VNet")
        self.step.genInfo(" Successfully updated Azure NM Resource Rule with new VNet ")
        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)















