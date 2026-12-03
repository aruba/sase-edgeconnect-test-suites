import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc19_Change_Bgp_Asn_Number
]
class TestChangeBgpAsnNumber(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56466: Change BGP ASN number in appliance and verify Tunnels are re-established
        author: srajappa
        """

        def test_Change_Bgp_Asn(self):
            self.step.genStep("Change BGP ASN number in appliance")
            output=self.spsessions1.execute("show bgp summary")
            out=re.findall(r'ASN:\s+[0-9]+',output)
            old_asn=out[0].split(":")[1].strip()
            new_asn=int(old_asn)+5
            self.spsessions1.execute("bgp disable")
            self.spsessions1.execute("bgp asn "+str(new_asn))
            self.spsessions1.execute("bgp enable")
            time.sleep(150)
            self.asn_gms = getGmsRestSession(GmsRestURL.BGPSTATE %self.netpk1)
            if self.beyond9010:
                #logger.info("Expected: "+str(new_asn)+"Actual:"+str(self.asn_gms['summary']['local_asn']))
                self.assertEqual(self.asn_gms['summary']['local_asn'], new_asn) #9.0 changes
            else:
                #logger.info("Expected: " + str(new_asn) + "Actual:" + str(self.asn_gms['summary']['local_asn']))
                self.assertEqual(self.asn_gms['summary']['local_asn'],new_asn) #8.3.1 changes
            self.step.genStep("Verify workload access")
            self.vmip = self.getAzureVmInterfaceIp()
            self.result=self.VerifyPing(self.tgs[0]['tgsess'], self.vmip)
            self.assertTrue(self.result)
            self.assertEqual(self.Verify_Thirdparty_Tunnel(), True)
            self.spsessions1.execute("bgp disable")
            self.spsessions1.execute("bgp asn "+str(old_asn))
            self.spsessions1.execute("bgp enable")
            time.sleep(180)







