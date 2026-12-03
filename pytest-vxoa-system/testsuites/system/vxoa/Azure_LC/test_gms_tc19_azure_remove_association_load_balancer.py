import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc19_azure_remove_association_load_balancer
]
class test_gms_tc19_azure_remove_association_load_balancer(SystemAzureLCTemp, TestCase):
    """
    Remove Azure NM VWAN Hub Association for Load Balancer
    
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Get vEdge Connect NEPK and hostname
    2. Remove Azure NM VWAN Hub Association for Load Balancer
    3. Verify Azure NM VWAN Hub Association update

    """

    def test_gms_tc19_azure_remove_association_load_balancer(self):

        self.step.genStep("############### Starting Test Case: %s ################" % self._testMethodName)

        self.step.genStep(" ############ Get vEC NEPK and hostname ###########")
        azure_vEC_nepk = ""
        azure_vEC_hostname = ""
        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break

        vhub_name     = self.azure_nm_vwan_hub_name
        vhub_id = [self.azure_base_id+"virtualHubs/"+vhub_name]
        self.step.genInfo("VHub Name: " + vhub_name)
        self.step.genInfo("VHub ID: " + str(vhub_id))

        data = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genInfo("Current Azure NM VWAN Hub Association: " + str(data))

        self.step.genStep('################# Remove all associations for the vEdge Connect: #######################'
                          '' + azure_vEC_hostname)

        for item in data:
            if item['nepk'] == azure_vEC_nepk:
                item['vhub_id'] = []
                item['routeserver_id'] = []
                item['loadbalancer_id'] = []
                item['timestamp'] = 0
                break
        else:
            self.step.genError("Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)
            assert_false(True, "Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)

        postGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE,data)
        output = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genStep("############### Verifying Azure NM VWAN Hub Association update ################")
        for assoc in output:
            if assoc['nepk'] == azure_vEC_nepk:
                self.step.genInfo("Found the updated association details: " + str(assoc))
                assert_true(len(assoc['vhub_id']) == 0, "Failed to remove vHub association")
                break
        else:
            self.step.genError("Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)
            assert_false(True, "Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)

        self.step.genInfo("Successfully removed Load Balancer association on " + azure_vEC_hostname )
        time.sleep(100)

        # for i in range(10):
        #     static_routes = getGmsRestSession(GmsRestURL.GET_ALL_SUBNETS_NEPK % azure_vEC_nepk)
        #     if len(static_routes) == 0:
        #         self.step.genInfo("Verified: No static routes present on vEdge Connect: " + azure_vEC_hostname)
        #         break
        #     else:
        #         self.step.genInfo("Static routes still present on vEdge Connect: " + azure_vEC_hostname +
        #                           ". Retrying after 30 seconds...")
        #         time.sleep(60)
        # else:
        #     self.step.genError("Static routes still exist after removing load balancer associations from vEdge Connect: " + azure_vEC_hostname)
        #     assert_false(True, "Static routes still exist after removing load balancer  associations from vEdge Connect: " + azure_vEC_hostname)
        #

        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)







