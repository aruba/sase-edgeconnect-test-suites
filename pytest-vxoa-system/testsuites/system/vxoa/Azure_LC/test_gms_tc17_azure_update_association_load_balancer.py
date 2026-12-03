import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc17_azure_update_association_load_balancer
]
class test_gms_tc17_azure_update_association_load_balancer(SystemAzureLCTemp, TestCase):
    """
    Update Azure NM VWAN Hub Association with new Load Balancer

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1.Get vEC NEPK and hostname
    2.Update Azure NM VWAN Hub Association with new Load Balancer
    3.Verify Azure NM Load Balancer Association update

    """

    def test_gms_tc17_azure_update_association_load_balancer(self):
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
        lb_name = "sp-automated-"+self.azure_lb_name+"-ilb"
        lb_id = self.azure_base_id+"loadBalancers/"+lb_name
        self.step.genInfo(" Load Balancer ID: " + lb_id )

        self.step.genInfo("Fetching existing association details ")
        data = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genInfo("Current Azure NM Load Balancer Association: " + str(data))

        self.step.genStep("############# Update Azure NM VWAN Hub Association with new Load Balancer ################")

        for index,n in enumerate(data):
            if n['nepk'] == azure_vEC_nepk:
                list_no = index

        data[list_no]['nepk'] = azure_vEC_nepk
        data[list_no]['loadbalancer_id'] = [lb_id]
        data[list_no]['timestamp'] = 0
        self.step.genInfo("Updated data to be sent: " + str(data))
        postGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE,data)

        time.sleep(200)
        self.step.genStep("############# Verifying Azure NM Load Balancer Association update ################")
        output = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genInfo("Updated Azure NM Load Balancer Association: " + str(output))
        for assoc in output:
            if assoc['nepk'] == azure_vEC_nepk:
                self.step.genInfo("Found the updated association details: " + str(assoc))
                assert_true(lb_id == assoc['loadbalancer_id'][0], "Failed to update Load Balancer association")
                break

        self.step.genInfo("Successfully updated Azure NM Load Balancer Association on " + azure_vEC_hostname )

        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)











