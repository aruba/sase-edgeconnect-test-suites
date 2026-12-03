import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc99_azure_del_acct

]
class test_gms_tc99_azure_del_acct(SystemAzureLCTemp, TestCase):
    """
    Delete & Verify Azure account in Azure Network Manager subscription

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1. Delete Azure account in subscription
    2. Verify if Azure account is deleted successfully in subscription

    """

    def test_gms_tc99_azure_del_acct(self):
        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Deleting Azure account in subscription : %s ################" % self.azure_acct_name)
        self.delete_azure_acct_in_subsribtion(self.azure_acct_name)
        time.sleep(20)
        self.step.genStep("############### Verifying Azure account deletion in subscription ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ACCT)
        acct_names = [acct['name'] for acct in output]
        assert_true(self.azure_acct_name not in acct_names, "Failed to delete Azure account in subscription")

        self.step.genInfo(" Successfully deleted Azure account in subscription : %s " % self.azure_acct_name)
        self.step.genInfo(" Account details : %s " % output)

        self.step.genStep("############### Ending Test Case %s ################" % self._testMethodName)






