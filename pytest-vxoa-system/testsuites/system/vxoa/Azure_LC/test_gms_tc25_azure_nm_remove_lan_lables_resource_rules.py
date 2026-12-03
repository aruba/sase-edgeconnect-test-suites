import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc25_azure_nm_remove_lan_lables_resource_rules
]
class test_gms_tc25_azure_nm_remove_lan_lables_resource_rules(SystemAzureLCTemp, TestCase):
    """
    Remove Azure Network Manager Lan Side network labels and Resource Rules

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1. Get vEC NEPK and hostname
    Remove Azure Network Manager Lan Side network labels
    2. Removing all LAN labels and Resource Rules associated with vEdge Connect.
    3. Verifying Azure NM Resource Rules after deletion
    4. Verify Azure Network Manager LAN Side network labels update

    """

    def test_gms_tc25_azure_nm_remove_lan_lables_resource_rules(self):

        self.step.genStep("############### Starting Test Case: %s ################" % self._testMethodName)

        self.step.genStep("############ Get vEC NEPK and hostname ###########")
        azure_vEC_nepk = ""
        azure_vEC_hostname = ""
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break
        self.step.genInfo("vEdge Connect NEPK: " + azure_vEC_nepk)
        self.step.genInfo("vEdge Connect Hostname: " + azure_vEC_hostname)

        data = []
        output = getGmsRestSession(GmsRestURL.AZURE_NM_CREATE_RESOURCE_RULE)
        self.step.genInfo("Current Azure NM Resource Rules: " + str(output) )

        self.step.genStep("################ Removing all LAN labels and Resource Rules associated with vEdge Connect: "
                          + azure_vEC_hostname +"#####################")
        postGmsRestSession(GmsRestURL.AZURE_NM_CREATE_RESOURCE_RULE, data)
        time.sleep(20)
        output = getGmsRestSession(GmsRestURL.AZURE_NM_CREATE_RESOURCE_RULE)

        self.step.genStep("################# Verifying Azure NM Resource Rules after deletion: " + str(output)+
                          "####################")
        assert_true(len(output) == 0, "Failed to delete all Azure NM Resource Rules")

        self.step.genInfo("Successfully removed all resource Rules on " + azure_vEC_hostname)

        data = {"ids": [[], []]}
        postGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_LANINTERFACES, data)
        time.sleep(20)

        output = getGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_LANINTERFACES)
        self.step.genStep("################## Verifying Azure NM LAN Interfaces after disassociation: " + str(output)+
                          "#######################")

        self.step.genInfo("Successfully removed all LAN labels from Azure Network Manager")
        self.step.genStep("############### Ending Test Case: %s ################" % self._testMethodName)










