import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc18_azure_verify_load_balancer_routes
]
class test_gms_tc18_azure_verify_load_balancer_routes(SystemAzureLCTemp, TestCase):
    """
    Verify Load Balancer Static routes in Azure vEdge Connect.

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Get vEdge Connect NEPK and hostname
    2. Verify Static routes for Load Balancer

    """

    def test_gms_tc18_azure_verify_load_balancer_routes(self):

        self.step.genStep("############### Starting test suite: %s ################" % self._testMethodName)
        self.step.genStep(" ############ Get vEC NEPK and hostname ###########")
        azure_vEC_nepk = None
        azure_vEC_hostname = None


        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                azure_vEC_hostname = app['hostName']
                break

        self.step.genStep("############# Verifying Static routes for Load Balancer #####################")
        lb_name = "sp-automated-" + self.azure_lb_name + "-ilb"
        self.step.genInfo("Load Balancer Name: " + lb_name)
        lb_id = self.azure_base_id + "loadBalancers/" + lb_name
        self.step.genInfo("Load Balancer ID: " + lb_id)

        for i in range(5):
            self.step.genInfo("Attempt %d: Fetching static routes for Azure vEdge Connect" % (i+1))
            static_routes = getGmsRestSession(GmsRestURL.GET_ALL_SUBNETS_NEPK % azure_vEC_nepk)
            static_routes_all = static_routes['subnets']['NotSupported']['entries']
            azure_static_routes = []
            for route in static_routes_all:
                try:
                    if "ThirdParty_Azure_"+lb_name in route['config']['comment']:
                        azure_static_routes.append(route)
                except:
                    pass
            if len(azure_static_routes) > 0:
                break
            else:
                self.step.genInfo("No static routes found yet for Azure vEdge Connect. Retrying in 2 minutes...")
                time.sleep(120)
        else:
            self.step.genError("No static routes found for Azure vEdge Connect after multiple attempts.")

        static_routes = getGmsRestSession(GmsRestURL.GET_ALL_SUBNETS_NEPK % azure_vEC_nepk)
        self.step.genInfo("Static Routes: " + str(static_routes))
        static_routes_all = static_routes['subnets']['NotSupported']['entries']
        azure_static_routes = []
        for route in static_routes_all:
            try:
                if "ThirdParty_Azure_"+lb_name in route['config']['comment']:
                    azure_static_routes.append(route)
            except:
                pass
        assert_true(len(azure_static_routes) > 0, "No static routes found for Azure vEdge Connect")
        self.step.genInfo("Static routes found for Azure vEdge Connect: " + str(azure_static_routes))
        self.step.genInfo(" Successfully verified BGP peers and static routes for Azure vEdge Connect ")
        self.step.genStep("################## Ending test case: %s ################" % self._testMethodName)


















