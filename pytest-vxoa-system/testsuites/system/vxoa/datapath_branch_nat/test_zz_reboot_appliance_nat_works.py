import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_reboot_appliance_nat_works,
    pytest.mark.datapath_branch_nat_mini
]
class TestRebootApplianceNATWorks(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53397 :Reboot the appliance and verify that NAT works
    author: Roxanne

    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip']+'/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def configNATPool(self, sp):
        pass

    def test_reboot_appliance_nat_works(self):
        self.systemVxoaBranchNatTemp()

    def configureProtocals(self):
        self.step.genStep("Reboot appliance")
        response = self.spsessions[0].execute("reboot")
        if "save first" in response:
            self.spsessions[0].execute("yes")
        time.sleep(15)
        session.waitForAppliancesToReboot([self.spsessions[0]])
        self.spsessions[0].close()
        self.step.genInfo("Sleep 80 seconds.")
        time.sleep(80)
        self.spsessions[0] = ApplianceSession(self.sps[0])