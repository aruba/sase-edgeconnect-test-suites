import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_zzz_teardown_tc17_Delete_Vpn_Connection
]
class TestDeleteVpnConnection(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56472: Delete Vpn Connection in Azure and verify tunnels and appliance to vwan association in orchestrator is down
        author: srajappa
        """
        def test_delete_vpn_connection(self):
            self.step.genStep("Delete Associate Vwan to appliance")
            data = {self.drive_data["vwan_association"][0]: []}
            self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN, data)
            time.sleep(10)
            self.vwan = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN)
            #logger.info(self.vwan)
            self.assertEqual([], self.vwan[self.drive_data["vwan_association"][0]])
            self.step.genStep("delete vpn connection associated to hub in azure")
            self.result=self.GetVpnConnection()
            logger.info(self.result)
            self.DeleteVpnConnection(self.result)
            time.sleep(300)
            self.step.genStep("Delete Overlay.")
            self.rest.removeApplyOverlay()
            self.step.genStep("remove interface labels for appliance")
            data={
                  "ids": [[],[]]
                  }
            self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES, data)
            self.lables=getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES)
            #logger.info(self.lables)
            self.assertEqual([], self.lables[0])
            self.step.genStep("ping branch to branch connectivity")
            self.result=self.VerifyPing(self.tgs[0]['tgsess'], self.tg2_eth1_ip)
            self.assertIs(self.result,False)
            deleteGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_SUBSCRIPTION)
            # if self.beyond9010:
            #     self.delete_vrf_segments()
            #     self.disable_vrf()
            self.rest.delOverlays()
            pingAbort(src_tg=self.tgs2[0])
            pingAbort(src_tg=self.tgs[0])
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            abortSendTrafficsByTcpPerf(self.tgs[0], self.tgs2[0])
            abortSendTrafficsByIperf(server_tg_infos=self.tgs[0], client_tg_infos=self.tgs2[0])
            clearAllTgInfos(self.tgses)
            list(map(lambda x: x.close(), self.spsessions))
            count=self.verify_vti(self.drive_data["vti_global_pool"][0])
            self.assertEqual(count,0)
            for ap in self.netpk:
                status = getGmsRestSession(GmsRestURL.BGPSTATE % ap)
                self.assertFalse("neighbor" in status)
            sites=self.getVpnSiteList()
            site_list=[]
            logger.info("verify vpn sites are deleted in azure portal")
            for i in sites["value"]:
                logger.info(i["tags"]["applianceName"])
                site_list.append(i["tags"]["applianceName"])
            for i in self.sp_name:
                if i in site_list:
                    raise Exception("Site not deleted in azure portal")
            logger.info("verify underlay tunnels are deleted")
            for i in self.netpk :
                tun=getGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS % i)
                if len(tun) > 0:
                    raise Exception("Tunnels not deleted")



