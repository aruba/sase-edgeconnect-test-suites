import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc05_azure_deploy_vedge_connect
]
class test_gms_tc05_azure_deploy_vedge_connect(SystemAzureLCTemp, TestCase):
    """
    Deploy Virtual Edge Connect using One click deployment and Verify VEdge Connect deployment.

    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Getting existing VEdge Connect in subscription
    1. Deploy VEdge Connect using One click deployment in Azure VNet.
    2. Verify VEdge Connect deployment status

    """

    def test_gms_tc05_azure_deploy_vedge_connect(self):

        self.step.genStep("################# Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############### Getting existing VEdge Connect in subscription ################")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VEDGE_CONNECT)
        self.step.genInfo("Existing VEdge Connect in subscription : %s " % output)
        self.step.genStep("############### Deploy VEdge Connect using One click deployment in Azure VNet. : %s ################" %
                          self.azure_vedge_connect_name)

        self.deploy_vedge_connect(self.azure_vedge_connect_name, self.azure_acct_name, self.azure_resource_group,
                                 self.azure_vedge_connect_region,self.azure_vedge_connect_vnet_cidr,
                                  self.azure_vedge_connect_instance_type,self.azure_vedge_connect_avail_option,
                                  self.azure_vedge_connect_ssh_pub_key)

        self.vedge_connect_id = self.get_vedge_connect_id(self.azure_vedge_connect_name)
        self.step.genInfo("VEdge Connect ID: %s" % self.vedge_connect_id)
        self.step.genStep("############## Verifying VEdge Connect deployment status ##################")
        for i in range(10):
            time.sleep(60)
            status = self.verify_vedge_connect_deployment_status(self.vedge_connect_id, exp_status=3)
            if status == True:
                break
        self.step.genInfo(" VEdge Connect deployment status: %s " % status)
        assert_true(status, "VEdge Connect deployment failed")
        output = getGmsRestSession(GmsRestURL.AZURE_GET_VEDGE_CONNECT)
        vedge_connect_names = [vc['name'] for vc in output]
        assert_true(self.azure_vedge_connect_name in vedge_connect_names, "Failed to deploy VEdge Connect")
        self.step.genInfo("Successfully deployed VEdge Connect : %s in VNet CIDR : %s" %
                          (self.azure_vedge_connect_name,self.azure_vedge_connect_vnet_cidr))
        self.step.genInfo(" VEdge Connect details : %s " % output)

        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)






