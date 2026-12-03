import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc09_azure_update_network_labels
]
class test_gms_tc09_azure_update_network_labels(SystemAzureLCTemp, TestCase):
    """
    Update Azure Network Manager Lan Side network labels
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1.Get network label ID
    2.Update Azure Network Manager Lan Side network labels

    """

    def test_gms_tc09_azure_update_network_labels(self):
        self.step.genStep("############### Starting Test Case : %s ################" % self._testMethodName)

        self.step.genStep("############# Get network label ID ##############################")
        nm_label_name = [self.azure_nm_label_name]
        nm_label_id = self.get_label_id(nm_label_name, int_type='lan')
        assert_true(nm_label_id is not None, "Failed to get NM label ID")

        self.step.genStep("############### Updating Network Manager label : %s ################" % self.azure_nm_label_name)

        data = {"ids":[[nm_label_id[0]],[]]}
        postGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_LANINTERFACES,data)
        time.sleep(10)
        self.step.genInfo("Successfully updated Azure Network Manager Lan Side network labels")
        self.step.genStep("############### End of Test Case : %s ################" % self._testMethodName)












