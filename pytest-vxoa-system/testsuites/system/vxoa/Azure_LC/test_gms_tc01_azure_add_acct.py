import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc01_azure_add_acct

]
class test_gms_tc01_azure_add_acct(SystemAzureLCTemp, TestCase):
    """
    Add & Verify Azure account in Azure Network Manager subscription
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Getting existing Azure accounts in subscription
    2. Add Azure account in subscription
    3. Verify if Azure account is added successfully in subscription

    """

    def test_gms_tc01_azure_add_acct(self):
        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)
        azure_acct = self.azure_acct_name
        self.step.genStep("############### Getting existing Azure accounts in subscription ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ACCT)
        self.step.genInfo(" Existing Azure accounts in subscription : %s " % output)
        self.step.genStep("############### Adding Azure account in subscription : %s ################" % azure_acct)
        self.add_azure_acct_in_subscription()
        time.sleep(20)
        self.step.genStep("############### Verifying Azure account addition in subscription ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ACCT)
        acct_names = [acct['name'] for acct in output]
        assert_true(azure_acct in acct_names, "Failed to add Azure account in subscription")
        self.step.genInfo("Successfully added Azure account in subscription : %s " % azure_acct)
        self.step.genInfo(" Account details : %s " % output)
        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)






