import time

import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_azure_lc,
    pytest.mark.test_gms_tc11_azure_update_association_vwan_hub
]
class test_gms_tc11_azure_update_association_vwan_hub(SystemAzureLCTemp, TestCase):
    """
    Update Azure NM VWAN Hub Association with new Vwan Hub
    author: Nithya Veluswamy
    Category/group: Cloud Services
    Feature: Azure Lan Side Connectivity
    Supported version: 9.6.x.x +
    author:Nithya Veluswamy

    STEPS:
    1.Get vEC NEPK and hostname
    2.Update Azure NM VWAN Hub Association with new VHub
    3.Verify Azure NM VWAN Hub Association update

    """

    def test_gms_tc11_azure_update_association_vwan_hub(self):

        self.step.genStep("################# Test Case: %s ###################" % self._testMethodName)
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

        self.step.genInfo("VHub ID: " + str(vhub_id))

        data = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)
        self.step.genInfo("Current Azure NM VWAN Hub Association: " + str(data))

        self.step.genStep(" ########### Update Azure NM VWAN Hub Association with new VHub #############")
        data =  [
            {
                "nepk":azure_vEC_nepk,
                "priority":0,
                "vhub_id":[],
                "routeserver_id":[],
                "loadbalancer_id":[],
                "timestamp":0
            }
        ]
        data[0]['nepk'] = azure_vEC_nepk
        data[0]['vhub_id'] = vhub_id
        data[0]['timestamp'] = 0
        self.step.genInfo("Updated data to be sent: " + str(data))
        postGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE,data)

        self.step.genInfo("Waiting for 150 seconds for the update to reflect in GMS")
        time.sleep(300)
        output = getGmsRestSession(GmsRestURL.AZURE_NM_ASSOCIATE)

        self.step.genStep("############ Verifying Azure NM VWAN Hub Association update ##############")
        for assoc in output:
            if assoc['nepk'] == azure_vEC_nepk:
                assert_true(vhub_id == assoc['vhub_id'], "Failed to update Azure NM VWAN Hub Association with new VHub")

        self.step.genInfo("Successfully updated Azure NM VWAN Hub Association with new VHub")
        self.step.genStep("############## End of Test Case %s ################" % self._testMethodName)












