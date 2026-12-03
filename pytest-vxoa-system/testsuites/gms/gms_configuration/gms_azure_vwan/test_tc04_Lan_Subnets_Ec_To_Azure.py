import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc4_azure_vwan_lan_subnets
]
class TestAzureVwanLanSubnet(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56468: LAN subnet routes shared from EC device to Azure through BGP over IPsec tunnels
        author: srajappa
        """
        #Pre-requisite: Test case 1 & test case 2 should pass
        #1. Check the LAN network connected to Edge connect devices from configuration, routes tab

        def test_VerifyLanSubnets(self):
            self.subnet1 = ".".join(self.tg2_eth1_ip.split(".")[:3])
            ip=self.subnet1+".0%2F24"
            ip1 = self.subnet1+".0/24"
            self.step.genStep("Verify lan subnets are learned between appliance")
            self.subnets=getGmsRestSession(GmsRestURL.SUBNETS_FALSE % self.netpk1+"&"+"subnet="+ip)
            #logger.info(self.subnets["subnets"]["entries"])
            logger.info(self.subnet1+".0/24")
            self.subnet_list=self.subnets["subnets"]["entries"]
            x=[x for x in self.subnet_list if ip1 in x["state"]["prefix"]]
            logger.info(x)
            assert_true(len(x)!=0)











