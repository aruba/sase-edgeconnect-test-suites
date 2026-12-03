import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_aaa_setup_tc1_add_subscription
]
class TestAddSubscription(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56459:Onboarding and authentication
        Login to orchestrator and add subscription and verify connected status
        author: srajappa
        """

        def test_OnboardingAuthentication(self):
            """Get the Azure account created. Create resource group, hub, vWAN, an application, and storage account with container on Azure portal. Hub, vWAN should be mapped to the same resource group created."""
            self.step.genStep("Add subscription details in gms")
            GmsAzureTemp.addAzureSubscription(self,self.drive_data["subscription_id"][0],self.drive_data["tenant_id"][0],self.drive_data["client_id"][0],self.drive_data["client_secret"][0],self.drive_data["storage_account_name"][0],self.drive_data["storage_account_key"][0],self.drive_data["storage_url"][0])
            time.sleep(60)
            self.step.genStep("Verify azure subscription")
            self.output = GmsAzureTemp.getAzureSubscription(self)
            self.assertEqual(self.drive_data["subscription_id"][0], self.output["subscriptionId"])
            # self.step.genStep("Verify subsccription Connectivity status")
            # self.output = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_CONNECTIVITY)
            # #logger.info("Actual:"+str(self.output["connectivity"])+", Expected:1")
            # self.assertEqual(self.output["connectivity"], 1)


