import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc13_Tunnel_Verification_With_Link_Flap
]
class TestTunnelVerificationWithLinkFlap(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56462: Verify Tunnel verification with link flap emulation
        author: srajappa

        1. Verify the test case 9 upon link flap emulation.
        WAN interface flap
        Tunnel, VTI interface flap
        BGP instance flap
        """
        #
        def test_VerifyWithLinkFlap(self):
            self.vmip = self.getAzureVmInterfaceIp()
            self.step.genStep('flap wan0 interface in ecva')
            self.spsessions2.execute("interface wan0 shutdown")
            self.spsessions2.execute("no interface wan0 shutdown")
            self.spsessions2.execute("interface wan0 shutdown")
            self.spsessions2.execute("no interface wan0 shutdown")
            time.sleep(80)
            self.step.genStep("verify ping to workload access")
            self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)
            self.step.genStep('flap vti and tunnel interface')
            output=self.spsessions2.execute("show tunnel summary")
            tunnel=re.findall(r'bondedTunnel_\d+',output)
            #logger.info(tunnel[0])
            self.spsessions2.execute("interface tunnel "+tunnel[0]+" admin down")
            self.spsessions2.execute("interface tunnel " + tunnel[0]+ " admin up")
            self.spsessions2.execute("interface tunnel " + tunnel[0] + " admin down")
            self.spsessions2.execute("interface tunnel " + tunnel[0] + " admin up")
            time.sleep(80)
            self.step.genStep("verify ping to workload access")
            self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)
            self.spsessions2.execute("bgp disable")
            self.spsessions2.execute("bgp enable")
            self.spsessions2.execute("bgp disable")
            self.spsessions2.execute("bgp enable")
            time.sleep(80)
            self.step.genStep("verify ping to workload access")
            self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)
            self.assertEqual(self.Verify_Thirdparty_Tunnel(), True)




