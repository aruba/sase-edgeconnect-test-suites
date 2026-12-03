import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc07_azure_add_account_in_network_manager,
]
class test_gms_tc07_azure_add_account_in_network_manager(SystemAzureLCTemp, TestCase):
    """
    Add the account in subsvription to Azure Network Manager and verify.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1. Get existing Azure accounts in Network Manager
    2. Add Azure account in Network Manager
    3. Verify if Azure account is added successfully in Network Manager

    """

    def test_gms_tc07_azure_add_account_in_network_manager(self):

        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genInfo(" Existing Azure accounts in Network Manager ")
        self.step.genInfo("Get EC NVA deployment ID")
        EC_NVA_dep_id = getGmsRestSession(GmsRestURL.AZURE_GET_VHUB_NVA)[0]['accountId']
        self.step.genInfo(" EC NVA deployment ID: %s " % EC_NVA_dep_id)
        assert_true(EC_NVA_dep_id is not None, "Failed to get Account ID")

        self.step.genStep("############### Add account in Azure Network Manager ##################")
        data = {
            "id": EC_NVA_dep_id,
            "name":self.azure_acct_name,
            "subscriptionId":self.azure_subscriptionId ,
            "tenantId":self.azure_tenantId,
            "clientId":self.azure_clientId,
            "clientSecret":"",
            "comment":"null"
        }
        postGmsRestSession(GmsRestURL.AZURE_NM_SUBSCRIPTION, data)
        time.sleep(20)

        self.step.genStep("############### Verifying Azure account addition in Network Manager ################")
        output = getGmsRestSession(GmsRestURL.AZURE_NM_SUBSCRIPTION)
        self.step.genInfo("Existing Azure accounts in Network Manager : %s " % output)

        acct_names = output['name']
        assert_true(self.azure_acct_name in acct_names, "Failed to add Azure account in Network Manager")
        self.step.genInfo("Successfully added Azure account in Network Manager : %s "
                          % self.azure_acct_name)
        self.step.genInfo(" Account details : %s " % output)
        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)
















