import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc22_azure_terminate_route_server
]
class test_gms_tc22_azure_terminate_route_server(SystemAzureLCTemp, TestCase):
    """
    Terminate Azure Route Server & Verify Route Server termination.

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1. Getting Route Server ID for termination
    2. Terminate Azure Route Server.
    2. Verify Route Server termination status

    """

    def test_gms_tc22_azure_terminate_route_server(self):

        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Getting Route Server ID for termination ################")
        self.rs_id = self.get_route_server_id(self.azure_rs_name)

        self.step.genInfo(" Route Server ID : %s" % self.rs_id)

        self.step.genStep("################ Terminating Azure Route Server #################")
        self.terminate_route_server(self.rs_id)
        time.sleep(30)
        self.step.genStep("############### Verifying Route Server termination ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ROUTESERVER)
        assert_true(output == [])
        self.step.genInfo("Successfully terminated Route Server : %s " % self.azure_rs_name)
        self.step.genInfo("Route Server details : %s " % output)
        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)




