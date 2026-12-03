import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc15_azure_verify_route_server_bgp_peers_and_routes
]
class test_gms_tc15_azure_verify_route_server_bgp_peers_and_routes(SystemAzureLCTemp, TestCase):
    """
    Verify BGP peers and routes for Azure Route Server

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1.Get vEC NEPK and hostname
    2.Verify BGP peers for Azure Route Server
    3.Verify Static routes for Azure Route Server

    """

    def test_gms_tc15_azure_verify_route_server_bgp_peers_and_routes(self):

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

        rs_name = "sp-automated-" + self.azure_rs_name+ "-route-server"
        self.step.genInfo("Route Server Name: " + rs_name)
        self.step.genStep("############# Verifying BGP peers for Route Server #####################")
        bgp_neighbors = []
        for i in range(20):  # Retry up to 20 times
            try:
                output = getGmsRestSession(GmsRestURL.BGP_STATE_ALL_VRFS_NEIGHBOR % azure_vEC_nepk)
                self.step.genInfo("BGP Neighbors Output: " + str(output))
                if output['0'] is None or len(output['0']) == 0:
                    time.sleep(60)
                else:
                    break
            except Exception as e:
                self.step.genInfo(f"Attempt {i+1}: Failed to get BGP neighbors due to {e}. Retrying...")
        else:
            self.step.genInfo("Failed to retrieve BGP neighbors after multiple attempts.")

        bgp_neighbors = output['0'].keys()
        self.step.genInfo("BGP Neighbors: " + str(bgp_neighbors))
        assert_true(len(bgp_neighbors) == 2, "No BGP peers found for Azure vEdge Connect")
        self.step.genInfo("BGP peers found for Azure vEdge Connect: " + str(bgp_neighbors))

        self.step.genStep("############# Verifying Static routes for Azure Route Server #####################")
        static_routes = getGmsRestSession(GmsRestURL.GET_ALL_SUBNETS_NEPK % azure_vEC_nepk)
        self.step.genInfo("Static Routes: " + str(static_routes))
        static_routes_all = static_routes['subnets']['NotSupported']['entries']
        azure_static_routes = []
        for route in static_routes_all:
            try:
                #ThirdParty_Azure_sp-automated-rs_sptest-route-server
                if rs_name in route['config']['comment']:
                    azure_static_routes.append(route)
            except:
                pass
        assert_true(len(azure_static_routes) == 2, "No static routes found for Azure vEdge Connect")
        self.step.genInfo("Static routes found for Azure vEdge Connect: " + str(azure_static_routes))
        self.step.genInfo(" Successfully verified BGP peers and static routes for Route Server ")
        self.step.genStep("################## Ending test case: %s ################" % self._testMethodName)


















