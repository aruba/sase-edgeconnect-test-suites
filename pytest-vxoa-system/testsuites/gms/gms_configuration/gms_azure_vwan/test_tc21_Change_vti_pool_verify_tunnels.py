import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc21_Change_vti_subent_pool
]
class TestChangeBgpAsnNumber(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56466: ChangeVTI subnet pool in gms and verify Tunnels are re-established
        CFD's:VXOA-52072, GMS-20116, GMS-16384, GMS-16369
        Task id: TE-950
        author: srajappa
        """

        def test_Change_vti_subnet_pool(self):
            self.step.genStep("Change vti subenet pool in gms and verify tunnels ")
            data = {"ipAddress": self.drive_data["vti_global_pool"][2], "mask": self.drive_data["vti_global_pool"][1]}
            self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR, data)
            self.pool = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR)
            logger.info(self.pool)
            logger.info("Expected: " + self.drive_data["vti_global_pool"][2] + ", Actual:" + self.pool["ipAddress"])
            self.assertEqual(self.drive_data["vti_global_pool"][2], self.pool["ipAddress"])
            time.sleep(300)
            count = self.verify_vti(self.drive_data["vti_global_pool"][2])
            self.assertEqual(count, 4)
            nbr = self.verify_bgp_state()
            self.assertEqual(nbr, 4)
            self.step.genStep("Verify workload access")
            self.vmip = self.getAzureVmInterfaceIp()
            self.result=self.VerifyPing(self.tgs[0]['tgsess'], self.vmip)
            self.assertTrue(self.result)
            self.assertEqual(self.Verify_Thirdparty_Tunnel(), True)


        # def test_verify_pause_orchestration(self):
        #     self.step.genStep("verify during pause orchestration change in vti's dosent change any behaviour of tunnel configuration ")
        #     self.data={"paused": True}
        #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION, self.data)
        #     time.sleep(60)
        #     status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION)
        #     self.assertEqual(status["paused"],True)
        #     data = {"ipAddress": self.drive_data["vti_global_pool"][0], "mask": self.drive_data["vti_global_pool"][1]}
        #     self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR, data)
        #     self.pool = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR)
        #     logger.info(self.pool)
        #     logger.info("Expected: " + self.drive_data["vti_global_pool"][0] + ", Actual:" + self.pool["ipAddress"])
        #     self.assertEqual(self.drive_data["vti_global_pool"][0], self.pool["ipAddress"])
        #     time.sleep(60)
        #     count = self.verify_vti(self.drive_data["vti_global_pool"][2])
        #     self.assertEqual(count, 4)
        #     nbr = self.verify_bgp_state()
        #     self.assertEqual(nbr, 4)
        #     data = {"ipAddress": self.drive_data["vti_global_pool"][2], "mask": self.drive_data["vti_global_pool"][1]}
        #     self.output = postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR, data)
        #     self.pool = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_GMS_VTI_CIDR)
        #     logger.info(self.pool)
        #     time.sleep(10)
        #     self.data = {"paused": False}
        #     postGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION, self.data)
        #     time.sleep(60)
        #     status = getGmsRestSession(GmsRestURL.THIRDPARTYSERVICES_PAUSE_ORCHESTRATION)
        #     self.assertEqual(status["paused"],False)










