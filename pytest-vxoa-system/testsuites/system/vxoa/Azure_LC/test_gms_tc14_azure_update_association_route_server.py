import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc14_azure_update_association_route_server
]
class test_gms_tc14_azure_update_association_route_server(SystemAzureLCTemp, TestCase):
    """
    Update Azure NM Route Server Association with new Route Server
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEP:
    1.Get vEC NEPK and hostname
    2.Update Azure NM Route Server Association
    3.Verify Azure NM Route Server Association update

    """

    def test_gms_tc14_azure_update_association_route_server(self):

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

        rs_name = "sp-automated-"+self.azure_rs_name+"-route-server"
        rs_id = self.azure_base_id+"virtualHubs/"+rs_name

        data = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genInfo("Current Azure NM VWAN Hub Association: " + str(data))

        self.step.genStep("############### Update Azure NM VWAN Hub Association ##############")

        for item in data:
            if item['nepk'] == azure_vEC_nepk:
                item['routeserver_id'] = [rs_id]
                item['timestamp'] = 0
        self.step.genInfo("Updated data to be sent: " + str(data))

        postGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE,data)
        time.sleep(200)
        self.step.genStep("############# Verifying Azure NM Route Server Association update ################")
        output = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        for assoc in output:
            if assoc['nepk'] == azure_vEC_nepk:
                assert_true(rs_id == assoc['routeserver_id'][0], "Failed to update Azure NM Route Server Association with new VHub")

        self.step.genInfo(" Successfully updated Route Server association on " + azure_vEC_hostname )
        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)












