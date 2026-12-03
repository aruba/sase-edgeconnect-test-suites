import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

from gmsrestsession import deleteGmsRestSession, GmsRestURL

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc21_azure_remove_vedge_connect_from_orch
]
class test_gms_tc21_azure_remove_vedge_connect_from_orch(SystemAzureLCTemp, TestCase):
    """
    Remove Virtual Edge Connect from Orchestration & Verify removal.

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Getting Azure vEdge Connect details from orchestration
    2. Remove VEdge Connect from Orchestration
    3. Verify VEdge Connect removal from Orchestration

    """

    def test_gms_tc21_azure_remove_vedge_connect_from_orch(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Getting Azure vEdge Connect details from orchestration ################")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break

        self.step.genStep("############# Removing Azure vEdge Connect from orchestration ##############")
        deleteGmsRestSession(GmsRestURL.APPLIANCE_DELETEFORDISCOVERY_ID % azure_vEC_nepk)
        time.sleep(20)

        self.step.genStep("############### Verifying Azure vEdge Connect removal from orchestration ################")
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)
        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                if app['nePk'] == azure_vEC_nepk:
                    self.step.genError("Azure vEdge Connect still present in orchestration after deletion")
                    assert_false(True, "Azure vEdge Connect still present in orchestration after deletion")
                    break
        else:
            self.step.genInfo("Azure vEdge Connect successfully removed from orchestration")

        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)












