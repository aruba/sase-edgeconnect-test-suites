import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_bbb_setup_tc2_Vwan_Orchestration
]
class TestVwanOrchestration(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56459: vWAN Orchestration, Add interface labels,add bgp asn range ,vti pool and vwan association in orchestrator and verify vpn site creation in azure and tunnels are established
        after associating vpn site to hub in azure
        author: srajappa
        """

        def test_VerifyVwanOrchestration(self):
             self.add_gms_interface_label()
             self.createBIO_azure(name=self.overlay)
             overlay_id = self.get_overlay_id(self.overlay)
             self.step.genStep("Add add interface labels for appliance")
             data={
                  "ids": [[self.drive_data["interface_label"][0],self.drive_data["interface_label"][1]],[]]
                  }
             self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES, data)
             self.lables=getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_INTERFACES)
             logger.info(self.lables)
             logger.info("Expected: "+str(self.drive_data["interface_label"][0])+",Actual: "+str(self.lables[0][0]))
             self.assertEqual(self.drive_data["interface_label"][0], self.lables[0][0])
             self.step.genStep("Add add vti ip pool")
             data = {"ipAddress": self.drive_data["vti_global_pool"][0], "mask": self.drive_data["vti_global_pool"][1]}
             self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR, data)
             self.pool=getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR)
             logger.info(self.pool)
             logger.info("Expected: "+self.drive_data["vti_global_pool"][0]+", Actual:"+self.pool["ipAddress"])
             self.assertEqual(self.drive_data["vti_global_pool"][0], self.pool["ipAddress"])
             self.step.genStep("Add bgp asn range")
             data = {"startRange":self.drive_data["bgp_asn_range"][0],"endRange":self.drive_data["bgp_asn_range"][1]}
             self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_BGP_ASN, data)
             self.asn = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_BGP_ASN)
             logger.info(self.asn)
             logger.info("Expected: "+str(self.drive_data["bgp_asn_range"][0])+", Actual:"+self.asn["startRange"])
             self.assertEqual(self.drive_data["bgp_asn_range"][0],self.asn["startRange"])
             time.sleep(30)
             self.step.genStep("Apply overlay configuration")
             data = [
                       {
                            "nePk": self.netpk1,
                            "overlayId": overlay_id
                       },
                       {
                            "nePk": self.netpk2,
                            "overlayId": overlay_id
                       }
                  ]

             logger.info(data)
             self.output = postGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION, data)
             self.overlay=getGmsRestSession(GmsRestURL.GMS_OVERLAYS_ASSOCIATION)
             logger.info(self.overlay)
             self.step.genStep("Associate Vwan to appliance")
             data={self.drive_data["vwan_association"][0]:[self.netpk1,self.netpk2]}
             logger.info(data)
             self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN, data)
             time.sleep(150)
             self.vwan=getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_AZURE_VIRTUALWAN)
             logger.info(self.vwan)
             logger.info("Expected: "+"["+self.netpk1+","+self.netpk2+"]")
             self.assertEqual([self.netpk1,self.netpk2], self.vwan[self.drive_data["vwan_association"][0]])
             self.step.genStep("Associate vpn site to a hub in azure")
             self.output=self.CreateVpnConnection()
             #logger.info(self.output)
             time.sleep(300)
             self.step.genStep("change admin distance in appliance")
             for sp in self.sps:
                 self.output = self.ChangeAdminDistance(sp=sp, sub_shared=40, sub_shared_bgp=40, sub_shared_ospf=40)
                 #logger.info(self.output)
             time.sleep(240)
             self.assertEqual(self.Verify_Thirdparty_Tunnel(),True)
             count=self.verify_vti(self.drive_data["vti_global_pool"][0])
             self.assertEqual(count,4)
             nbr=self.verify_bgp_state()
             self.assertEqual(nbr, 4)
             logger.info("verify underlay tunnels are created")
             for i in self.netpk:
                  tun = postGmsRestSession(GmsRestURL.GMS_TUNNEL_UNDERLAY_STATUS_POST, {"nePks": [i]})
                  logger.info(len(tun))








