import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc13_azure_remove_association_vEC
]
class test_gms_tc13_azure_remove_association_vEC(SystemAzureLCTemp, TestCase):
    """
    Remove Azure NM VWAN Hub Association for vEdge Connect
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1.Get vEC NEPK and hostname
    2.Remove Azure NM VWAN Hub Association for vEdge Connect
    3.Verify Azure NM VWAN Hub Association update

    """

    def test_gms_tc13_azure_remove_association_vEC(self):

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

        self.step.genInfo("Current Azure NM VWAN Hub Association: Fetching existing association details")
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
        self.step.genInfo("Updated Azure NM VWAN Hub Association: " + str(output))

        self.step.genStep("############# Verifying Azure NM VWAN Hub Association update ################")

        for assoc in output:
            if assoc['nepk'] == azure_vEC_nepk:
                self.step.genInfo("Found the updated association details: " + str(assoc))
                assert_true(len(assoc['vhub_id']) == 0, "Failed to remove vHub association")
                break
        else:
            self.step.genError("Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)
            assert_false(True, "Could not find the association details for the vEdge Connect: " + azure_vEC_hostname)
        self.step.genInfo(" Successfully removed all associations on " + azure_vEC_hostname )

        for i in range(20):
            time.sleep(60)
            output = getGmsRestSession(GmsRestURL.BGP_STATE_ALL_VRFS_NEIGHBOR % azure_vEC_nepk)
            bgp_neighbors = output['0'].keys()
            self.step.genInfo(
                "BGP peers still exist after removing associations from vEdge Connect: " + str(bgp_neighbors))
            if len(bgp_neighbors) > 0:
                self.step.genInfo("BGP Neighbors Output after waiting for 60 seconds: " + str(output))
                continue
            else:
                self.step.genInfo("No BGP peers found after removing associations from vEdge Connect")
                break
        assert_true(len(bgp_neighbors) == 0, "BGP peers still exist after removing associations from vEdge Connect")
        self.step.genInfo("No BGP peers found after removing associations from vEdge Connect: " + str(bgp_neighbors))

        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)




