import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms_azure_vwan,
    pytest.mark.test_tc3_tc20_Vm_Workload_Access
]
class TestVmWorkloadAccess(GmsAzureTemp,unittest.TestCase):
        """
        VXOA-56467: TC3 and TC20 Verify icmp rechability from tg1 and tg2 to workload Vm associated to Hub1 in azure
        author: srajappa
        """
        #Pre-requisite: Test case 1 & test case 2 configuration Follow TC 9 for VNet and workload creation
        #test step: 1. Send ICMP request to the VM created on Azure
        #Tx and Rx flows, WAN routing details should use the ThirdParty Azure tunnels

        def test_VwanTraffic(self):

            self.step.genStep("ping workload vm to test tunnel traffic")
            self.vmip=self.getAzureVmInterfaceIp()

            if self.beyond9010:
                self.vrf_init()
                self.enable_vrf()
                self.add_segments(self.all_segments)
                time.sleep(60)
                self.enableSubnetSharing_vrf(sps=self.sps)
            self.SendPing(self.tgs[0]['tgsess'],self.vmip)
            self.SendPing(self.tgs2[0]['tgsess'], self.vmip)
            time.sleep(10)
            self.step.genStep("verify flow has thirdparty tunnel information")
            self.flow=self.GetFlowWithSequenceId(netpk=self.netpk2,src=self.tb_para['TG2_DPIP'],dst=self.vmip,protocol="icmp",key='WAN routing',val="ThirdParty_Azure")
            self.assertTrue(self.flow)

            pingAbort(src_tg=self.tgs2[0])
            pingAbort(src_tg=self.tgs[0])
            self.spsessions2.execute("active-flows reset-all")
            self.spsessions1.execute("active-flows reset-all")
            self.step.genStep("ssh workload vm to test tunnel traffic")
            self.vmuser=self.GetAzureVmUser()
            #logger.info(self.vmuser["properties"]["osProfile"]["adminUsername"])
            self.vmip = self.getAzureVmInterfaceIp()
            ssh_cmd = "ssh -i id_rsa_167 "+self.vmuser["properties"]["osProfile"]["adminUsername"]+"@"+self.vmip
            self.output = self.tgs2[0]['tgsess'].execute("%s" % ssh_cmd)
            #logger.info(self.output)
            self.prompt=self.vmuser["properties"]["osProfile"]["adminUsername"]+"@"+self.drive_data["vm_name"][0]+":~$"
            if self.prompt in self.output:
                logger.info("ssh success to workload vm")
            else:
                logger.info("ssh failed to workload vm")
                return False
            self.output=self.GetFlowWithSequenceId(netpk=self.netpk2,src=self.tb_para['TG2_DPIP'],dst=self.vmip,protocol="tcp",key='WAN routing',val="ThirdParty_Azure")
            self.assertTrue(self.output)
            self.tgs2[0]['tgsess'].execute("exit")



