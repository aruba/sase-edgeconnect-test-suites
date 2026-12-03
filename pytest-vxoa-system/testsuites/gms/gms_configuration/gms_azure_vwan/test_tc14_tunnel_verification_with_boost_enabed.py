import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc14_Verification_With_boost_enabled
]
class TestVerificationWithBoostEnabled(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56463: Tunnel establishment and workload access with boost enabled on the appliances
        author: srajappa
        """
        #
        def test_VerificationWithBoostEnabled(self):
            self.gmsrest = GmsRest()
            self._enable_boost_in_gms()
            self._enable_boost_in_ap()
            time.sleep(60)
            self.vmip = self.getAzureVmInterfaceIp()
            self.step.genStep("verify ping to workload access")
            self.SendPing(self.tgs2[0]['tgsess'],self.tg1_eth1_ip)
            detail = self.GetFlow(self.netpk2, src=self.tg2_eth1_ip, dst=self.tg1_eth1_ip,protocol="icmp")
            #logger.info(detail[1]["Optimization"]['Optimization'])
            if self.beyond9010:
                #logger.info("Expected: Yes"+",Actual:"+detail[1]["Optimization"]['Optimization'][2]['TCP Acceleration Configured'])
                self.assertEqual(detail[1]["Optimization"]['Optimization'][2]['TCP Acceleration Configured'],'Yes')
            else:
                #logger.info("Expected: Yes"+",Actual:"+detail[1]["Optimization"]['Optimization'][2]['TCP Acceleration Configured'])
                self.assertEqual(detail[1]["Optimization"]['Optimization'][2]['TCP Acceleration Configured'], 'Yes')
                self.assertEqual(detail[1]["Optimization"]['Optimization'][23]['Header Compression'],'Yes')
                self.assertEqual(detail[1]["Optimization"]['Optimization'][24]['Payload Compression'],'Yes')

        def _enable_boost_in_ap(self):
            for sp in self.sps:
                self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                self.output["sysConfig"]["license"]['ecBoost']=True
                self.output["sysConfig"]["license"]['ecBoostBW'] = 4000
                self.output = appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
                #logger.info(self.output)


        def _enable_boost_in_gms(self):
            overlay_id= self.get_overlay_id(self.overlay)
            self.bio = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id)
            #self.bio[0]['boostTraffic']=True
            logger.info(self.bio)
            self.gmsrest.updateOverlay(overlay_id, data={"boostTraffic": True})
            #putGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id, self.bio)


        def tearDown(self):
            pingAbort(src_tg=self.tgs2[0])
            for sp in self.sps:
                self.output = applianceGetBySp(RestURL.DEPLOYMENT, sp)
                self.output["sysConfig"]["license"]['ecBoost']=False
                self.output["sysConfig"]["license"]['ecBoostBW'] = 0
                self.output = appliancePostBySp(tail_url=RestURL.DEPLOYMENT, data=self.output, sp=sp)
                #logger.info(self.output)
                overlay_id = self.get_overlay_id(self.overlay)
                self.bio = getGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id)
                #self.bio[0]['boostTraffic']=False
                #logger.info(self.bio)
                #putGmsRestSession(GmsRestURL.OVERLAYS_CONFIG_WITH_ID %overlay_id, self.bio)
                self.gmsrest.updateOverlay(overlay_id, data={"boostTraffic": False})

