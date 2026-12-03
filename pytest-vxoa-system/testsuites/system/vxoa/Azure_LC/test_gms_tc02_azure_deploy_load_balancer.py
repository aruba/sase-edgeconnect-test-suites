import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc02_azure_deploy_load_balancer
]
class test_gms_tc02_azure_deploy_load_balancer(SystemAzureLCTemp, TestCase):
    """
    Deploy & Verify Load Balancer deployment in Azure Network Manager.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Deploy Load Balancer in Azure
    2. Verify Load Balancer deployment status

    """

    def test_gms_tc02_azure_deploy_load_balancer(self):

        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############## Deploying Load Balancer in Azure ##################")
        self.deploy_load_balancer(self.azure_lb_name, self.azure_acct_name, self.azure_resource_group,
                                 self.azure_region,self.azure_vnet_name,self.azure_lb_probe_port,self.azure_lb_frontend_ip)
        self.lb_id = self.get_load_balancer_id(self.azure_lb_name)
        self.step.genInfo("Load Balancer ID: %s" % self.lb_id)

        self.step.genStep("############## Verifying Load Balancer deployment status ##################")
        for i in range(10):
            time.sleep(60)
            status = self.verify_load_balancer_deploy_status(self.lb_id,expect_status=3)
            if status == True:
                break
        assert_true(self.verify_load_balancer_deploy_status(self.lb_id,expect_status=3),
                    "Load Balancer deployment failed")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_LOADBALANCER)
        lb_names = [lb['name'] for lb in output]
        assert_true(self.azure_lb_name in lb_names, "Failed to deploy Load Balancer")

        self.step.genInfo("Successfully deployed Load Balancer : %s in VNet : %s " %
                          (self.azure_lb_name,self.azure_vnet_name))
        self.step.genInfo(" Load Balancer details : %s " % output)

        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)

