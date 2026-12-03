import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc12_azure_verify_vwan_hub_bgp_peers_and_static_routes
]
class test_gms_tc12_azure_verify_vwan_hub_bgp_peers_and_static_routes(SystemAzureLCTemp, TestCase):
    """
    Verify Azure account in Azure Network Manager subscription
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1.Get vEC NEPK and hostname
    2.Verify BGP peers for Azure vEdge Connect
    3.Verify Static routes for Azure vEdge Connect

    """

    def test_gms_tc12_azure_verify_vwan_hub_bgp_peers_and_static_routes(self):

        self.step.genStep("################## Starting test case: %s ################" % self._testMethodName)
        self.step.genStep(" ############ Get vEC NEPK and hostname ###########")
        azure_vEC_nepk = None
        azure_vEC_hostname = None


        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break
        self.step.genStep("############# Verifying BGP peers for Azure vEdge Connect #####################")
        bgp_neighbors = []

        for i in range(20):  # Retry up to 10 times
            try:
                output = getGmsRestSession(GmsRestURL.BGP_STATE_ALL_VRFS_NEIGHBOR % azure_vEC_nepk)
                if len(output['0']) == 0:
                    self.step.genInfo(f"Attempt {i + 1}: No BGP neighbors found. Retrying...")
                    time.sleep(60)
                else:
                    break
            except Exception as e:
                self.step.genInfo(f"Attempt {i+1}: Failed to get BGP neighbors due to {e}. Retrying...")
                time.sleep(60)
        else:
            self.step.genError("Failed to retrieve BGP neighbors after multiple attempts.")

        self.step.genInfo("BGP Neighbors Output: " + str(output))
        bgp_neighbors = output['0'].keys()
        self.step.genInfo("BGP Neighbors: " + str(bgp_neighbors))
        assert_true(len(bgp_neighbors) > 0, "No BGP peers found for Azure vEdge Connect")
        self.step.genInfo("BGP peers found for Azure vEdge Connect: " + str(bgp_neighbors))

        self.step.genStep("############# Verifying Static routes for Azure vEdge Connect #####################")
        static_routes = getGmsRestSession(GmsRestURL.GET_ALL_SUBNETS_NEPK % azure_vEC_nepk)
        self.step.genInfo("Static Routes: " + str(static_routes))
        static_routes_all = static_routes['subnets']['NotSupported']['entries']
        azure_static_routes = []
        for route in static_routes_all:
            try:
                if "ThirdParty_Azure_"+self.azure_nm_vwan_hub_name in route['config']['comment']:
                    azure_static_routes.append(route)
            except:
                pass
        assert_true(len(azure_static_routes) > 0, "No static routes found for Azure vEdge Connect")
        self.step.genInfo("Static routes found for Azure vEdge Connect: " + str(azure_static_routes))
        self.step.genInfo("Successfully verified BGP peers and static routes for Azure vEdge Connect ")
        self.step.genStep("################## Ending test case: %s ################" % self._testMethodName)


















