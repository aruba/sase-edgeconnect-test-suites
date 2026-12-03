import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc20_azure_terminate_vedge_connect
]
class test_gms_tc20_azure_terminate_vedge_connect(SystemAzureLCTemp, TestCase):
    """
    Terminate Virtual Edge Connect & Verify VEdge Connect termination.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Getting vEdge Connect ID for termination
    2. Terminate VEdge Connect in Azure VNet.
    3. Verify VEdge Connect termination status

    """

    def test_gms_tc20_azure_terminate_vedge_connect(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)
        self.step.genStep("############# Getting vEdge Connect ID for termination ###############")
        self.vedge_connect_id = self.get_vedge_connect_id(self.azure_vedge_connect_name)
        self.step.genInfo(" vEdge Connect ID : %s" % self.vedge_connect_id)
        self.step.genStep("################ Terminating Azure vEdge Connect #################")
        self.terminate_vedge_connect(self.vedge_connect_id)
        time.sleep(10)
        self.step.genInfo("############### Verifying vEdge Connect termination ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VEDGE_CONNECT)
        assert_true(output == [], "VEdge Connect termination failed")
        self.step.genInfo("Successfully terminated vEdge Connect : %s " %  self.azure_vedge_connect_name)
        self.step.genInfo("vEdge Connect details : %s " % output)
        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)












