import pytest
from api.common.gmsrestsession import *
from api.common.gms_dependency import *
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc10_data_persistance_reboot_appliance
]
class TestDataPersistanceOnReboot(GmsAzureTemp,RestURL,unittest.TestCase):
        """
        VXOA-56460: Reboot Appliance and verify data persistance,tunnel verification,access vm workload
        author: srajappa
        """

        def test_reboot_appliance(self):
             self.rebootAppliances()
             time.sleep(60)
             self.vmip = self.getAzureVmInterfaceIp()
             self.result = self.VerifyPing(self.tgs2[0]['tgsess'], self.vmip)
             self.assertTrue(self.result)
             self.assertEqual(self.Verify_Thirdparty_Tunnel(), True)

        def rebootAppliances(self):
            self.skip_errors = True
            self.step.genStep("Reboot appliance.")
            for spsession in self.spsessions:
                spsession.execute("write memory")
                spsession.execute("reboot")
            #self.assertTrue(session.waitForAppliancesToReboot(self.spsessions, unreachableTimeout=600, rebootTimeout=600,final_wait=60))
            list(map(lambda x: x.close(), self.spsessions))
            time.sleep(200)
            self.step.genStep("Recreate appliance sessions")
            self.spsessions1 = ApplianceSession(self.sps[0])
            self.spsessions2 = ApplianceSession(self.sps[1])
            self.spsessions = [self.spsessions1, self.spsessions2]
