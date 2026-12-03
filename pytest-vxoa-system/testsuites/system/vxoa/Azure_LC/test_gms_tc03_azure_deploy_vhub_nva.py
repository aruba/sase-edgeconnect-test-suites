import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc03_azure_deploy_vhub_nva
]
class test_gms_tc03_azure_deploy_vhub_nva(SystemAzureLCTemp, TestCase):
    """
    Deploy Vhub NVA & Verify Vhub NVA deployment.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1. Deploy VHub NVA in Azure
    2. Verify VHub NVA deployment status
    """

    def test_gms_tc03_azure_deploy_vhub_nva(self):
        self.step.genStep("################## Starting test case: %s ################" % self._testMethodName)
        self.azure_vhub_nva_name = self.drive_data["azure_vhub_nva_name"][0]
        self.azure_vhub_nva_scale_units = self.drive_data["azure_vhub_nva_scale_units"][0]

        self.azure_vhub_nva_asn = self.drive_data["azure_vhub_nva_asn"][0]
        self.azure_vhub_nva_ssh_pub_key = self.drive_data["azure_vhub_nva_ssh_pub_key"][0]

        self.step.genStep("##################### Deploying VHub NVA: %s ##################" % self.azure_vhub_nva_name)
        self.deploy_vhub_nva(self.azure_vhub_nva_name, self.azure_acct_name, self.azure_resource_group,
                             self.azure_vhub_nva_region,self.azure_vhub_nva_vnet,self.azure_vhub_nva_scale_units,
                             self.azure_vhub_nva_asn,self.azure_vhub_nva_ssh_pub_key)
        self.vhub_nva_id = self.get_vhub_nva_id(self.azure_vhub_nva_name)
        self.step.genInfo("VHub NVA ID: %s " % self.vhub_nva_id)

        self.step.genStep("############## Verifying VHub NVA deployment status ##################")
        status = self.verify_vhub_nva_deployment_status(self.vhub_nva_id,exp_status=3)
        self.step.genInfo("VHub NVA deployment status: %s" % status)
        assert_true(status, "VHub NVA deployment failed")

        output = getGmsRestSession(GmsRestURL.AZURE_GET_VHUB_NVA)
        vhub_nva_names = [vhub_nva['name'] for vhub_nva in output]
        assert_true(self.azure_vhub_nva_name in vhub_nva_names, "Failed to deploy VHub NVA")
        self.step.genInfo("Successfully deployed VHub NVA : %s in VNet : %s " %
                          (self.azure_vhub_nva_name,self.azure_vhub_nva_vnet))

        self.step.genInfo(" VHub NVA details : %s " % output)
        self.step.genStep("############### End of Test Case %s ################" % self._testMethodName)









