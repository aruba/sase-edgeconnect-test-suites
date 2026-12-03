import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc20_Change_bio_policy,
    pytest.mark.skip()
]
#@test(groups=["gms_azure_vwan","test_tc5_Change_bio_policy"])
class TestChangeBioPolicy(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56469: Change Interface lables in both the applaince in deployment page,associate vpn site connection in azure and verify tunnel establishment
        author: srajappa
        """
        def test_interface_lable_change(self):
            self.step.genStep("Change interface lables on both the appliance")
            for sp in self.sps:
                self.output=applianceGetBySp(RestURL.DEPLOYMENT, sp)
                #logger.info(self.output["modeIfs"][1]["applianceIPs"][0]["label"])
                if self.output["modeIfs"][1]["applianceIPs"][0]["label"]=="6":
                    self.output["modeIfs"][1]["applianceIPs"][0]["label"]="2"
                elif self.output["modeIfs"][1]["applianceIPs"][0]["label"]=="2":
                    self.output["modeIfs"][1]["applianceIPs"][0]["label"]="6"
                else:
                    continue
                #logger.info(self.output)
                appliancePostBySp(RestURL.DEPLOYMENT,self.output,sp)
                self.output1= applianceGetBySp(RestURL.DEPLOYMENT, sp)
                #logger.info(self.output1)
            time.sleep(360)
            self.step.genStep("Associate vpn site to a hub in azure")
            self.output = self.CreateVpnConnection()
            time.sleep(360)
            self.step.genStep("change admin distance in appliance to ensure traffic takes thirdparty tunnel")
            for sp in self.sps:
                self.output = self.ChangeAdminDistance(sp=sp, sub_shared=40, sub_shared_bgp=40, sub_shared_ospf=40)
                #logger.info(self.output)
            self.assertEqual(self.Verify_Thirdparty_Tunnel(), True)














