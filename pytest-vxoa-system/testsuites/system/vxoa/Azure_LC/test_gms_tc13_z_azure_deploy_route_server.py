import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc13_z_azure_deploy_route_server
]
class test_gms_tc13_z_azure_deploy_route_server(SystemAzureLCTemp, TestCase):
    """
    Deploy Route Server & Verify Route Server deployment.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Deploy Route Server in Azure VNet
    2. Verify Route Server deployment status

    """


    def test_gms_tc13_z_azure_deploy_route_server(self):
        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Deploying Route Server : %s in VNet: %s ################"
                         % (self.azure_rs_name,self.azure_vnet_name))

        self.rs_id = self.deploy_route_server(self.azure_rs_name, self.azure_acct_name, self.azure_resource_group,
                                 self.azure_region,self.azure_vnet_name,self.azure_rs_subnet)
        self.step.genStep("############### Verifying Route Server deployment status ##################")
        self.rs_id = self.get_route_server_id(self.azure_rs_name)
        time.sleep(600)

        for i in range(20):
            time.sleep(60)
            status = self.verify_route_server_deploy_status(self.rs_id,exp_status=3)
            if status == True:
                break


        assert_true(self.verify_route_server_deploy_status(self.rs_id,exp_status=3),
                    "Route server deployment failed")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_ROUTESERVER)
        rs_names = [rs['name'] for rs in output]
        assert_true(self.azure_rs_name in rs_names, "Failed to deploy route server")

        self.step.genInfo(" Successfully deployed Route Server : %s in VNet: %s "
                         % (self.azure_rs_name,self.azure_vnet_name))
        self.step.genInfo("Route Server details : %s" % output)


        data = {
                "jobCategory":"23",
                "config":{

                },
                "schedule":{
                    "runNow":True
                },
                "description":"Get Azure VHub, RouteServer and LoadBalancer resources data",
                "targetAppliance":{
                    "nePks":[

                    ],
                    "groupPks":[
                        "0.Network"
                    ]
                }
            }
        postGmsRestSession(GmsRestURL.GMS_JOB, data)



        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)






