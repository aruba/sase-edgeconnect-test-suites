import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc29_azure_terminate_vhub_nva
]
class test_gms_tc29_azure_terminate_vhub_nva(SystemAzureLCTemp, TestCase):
    """
    Terminate Azure vHub NVA & Verify vHub NVA termination.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Getting vHub NVA ID for termination
    2. Terminate vHub NVA.
    2. Verify vHub NVA termination status

    """

    def test_gms_tc29_azure_terminate_vhub_nva(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Getting vHub NVA ID for termination ################")

        self.vhub_nva_id = self.get_vhub_nva_id(self.azure_vhub_nva_name)
        self.step.genInfo("vHub NVA ID : %s " % self.vhub_nva_id)
        assert_true(self.vhub_nva_id is not None, "Failed to get vHub NVA ID")

        self.step.genStep("################ Terminating Azure vHub NVA #################")
        self.terminate_vhub_nva(self.vhub_nva_id)
        time.sleep(1200)

        self.step.genStep("############### Verifying vHub NVA termination ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VHUB_NVA)
        assert_true(output == [])
        self.step.genInfo("Successfully terminated vHub NVA : %s " %
                          self.azure_vhub_nva_name)
        self.step.genInfo("vHub NVA details : %s " % output)

        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)




