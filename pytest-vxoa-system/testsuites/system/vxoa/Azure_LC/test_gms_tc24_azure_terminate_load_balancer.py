import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc24_azure_terminate_load_balancer
]
class test_gms_tc24_azure_terminate_load_balancer(SystemAzureLCTemp, TestCase):
    """
    Terminate Azure Load Balancer & Verify Load Balancer termination.

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1. Getting Load Balancer ID
    2. Terminate Load Balancer in Azure VNet.
    2. Verify Load Balancer termination status

    """

    def test_gms_tc24_azure_terminate_load_balancer(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Getting Load Balancer ID for : %s ################" % self.azure_lb_name)
        self.lb_id = self.get_load_balancer_id(self.azure_lb_name)
        self.step.genInfo(" Load Balancer ID : %s" % self.lb_id)

        self.step.genStep("################ Terminating Azure Load Balancer #################")
        self.terminate_load_balancer(self.lb_id)
        time.sleep(20)
        self.step.genStep("############### Verifying Load Balancer termination ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_LOADBALANCER)
        assert_true(output==[])
        self.step.genInfo("Successfully terminated Load Balancer : %s " % self.azure_lb_name)
        self.step.genInfo("Load Balancer details : %s " % output)

        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)




