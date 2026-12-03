import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc08_azure_add_ln_label_to_vEC
]
class test_gms_tc08_azure_add_ln_label_to_vEC(SystemAzureLCTemp, TestCase):
    """
    Deploy Vhub NVA & Verify Vhub NVA deployment.
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +

    STEPS:
    1.Getting vEdge Connect NEPK details
    2.Get vEdge Connect deployment details
    3.Get network label ID
    4.Adding network label to vEdge Connect deployment
    5.Updating BGP ASN pool range
    6.Verify BGP ASN pool range update

    """

    def test_gms_tc08_azure_add_ln_label_to_vEC(self):

        self.step.genStep("############### Starting Test Case %s #######################" % self._testMethodName)

        self.step.genStep("############## Getting vEdge Connect NEPK details ######################")
        azure_vEC_nepk = None

        appliances = getGmsRestSession(GmsRestURL.APPLIANCE)

        for app in appliances:
            if app['platform'] == "Microsoft Azure":
                azure_vEC_nepk = app['nePk']
                break

        assert_true(azure_vEC_nepk is not None, "No Azure vEdge Connect found")
        self.step.genInfo("Azure vEdge Connect NEPK: " + str(azure_vEC_nepk))

        self.step.genStep("############# Get vEdge Connect deployment details ##############################")

        vEC_deployment = getGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % azure_vEC_nepk)
        assert_true(vEC_deployment is not None, "Failed to get vEdge Connect deployment details")

        self.step.genInfo("vEC_deployment :" + str(vEC_deployment))

        self.step.genStep("############# Get network label ID ##############################")
        nm_label_name = [self.azure_nm_label_name]
        nm_label_id = self.get_label_id(nm_label_name,int_type='lan')
        assert_true(nm_label_id is not None, "Failed to get network label ID")

        self.step.genInfo("Network label ID: %s " % nm_label_id )
        self.step.genStep("############## Adding network label to vEdge Connect deployment ######################")

        vEC_deployment['modeIfs'][0]['applianceIPs'][0]['label'] = nm_label_id[0]

        postGmsRestSession(GmsRestURL.APPLIANCE_REST_NEPK_DEPLOYMENT % azure_vEC_nepk, vEC_deployment)
        time.sleep(10)

        self.step.genInfo("Successfully added network label to vEdge Connect deployment ")

        self.step.genStep("############## Updating BGP ASN pool range ######################")

        data = {
            "startRange":self.azure_nm_bgp_asn_pool_range_1,
            "endRange":self.azure_nm_bgp_asn_pool_range_2
        }
        postGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_BGP_ASN_POOL,data)

        time.sleep(10)
        self.step.genStep("############## Verifying BGP ASN pool range update ######################")
        output = getGmsRestSession(GmsRestURL.AZURE_NM_UPDATE_BGP_ASN_POOL)
        self.step.genInfo(" Current BGP ASN pool range : %s " % str(output))
        assert_true(output['startRange'] == self.azure_nm_bgp_asn_pool_range_1 and output['endRange'] == self.azure_nm_bgp_asn_pool_range_2,
                    "Failed to update BGP ASN pool range")
        self.step.genInfo("Successfully updated BGP ASN pool range ")

        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)














