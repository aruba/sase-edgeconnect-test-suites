import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_CFD_Automation,
    pytest.mark.test_TE_1364_VXOA_75766_kernelthrowingerror
]
class test_TE_1364_VXOA_75766_kernelthrowingerror(SystemVxoaVRFTemp, TestCase):
    """
    VXOA-xxxx Automation enhancement for VXOA-75766
    Steps :-
       Deleting all segments and disable segmentation and make sure vrf is deleted in kernel and there are no error logs.
       Deleting the last interface referring a vrf, should remove the vrf in kernel and there are no error logs.
      Just adding vrf not creating a kernel vrf while associating the vrf to an interface creates the kernel vrf.

    author: Natasha
    Category/group:Vrf and segmantation
    CFD: TE-1364
    Supported version: 9.3.0+

    """

    def setUp(self):
        self.vrf_init()
        # '''
        self.sps = ApMgmGlobals.getallAppliance()
        self.sp1 = self.sps[0]
        self.spsession = ApplianceSession(self.sp1)
        self.fname = "var_log_msg.log"



    def test_TE_1364_VXOA_75766_kernelthrowingerror(self):
        applianceCliToShell(self.spsession)

        self.step.genInfo("Scenario 1: Just adding vrf not creating a kernel vrf while associating the vrf to an interface creates the kernel vrf.")
        self.add_segments(['Red'])

        self.seg_id = str(self.get_segment_id(segment="Red"))

        cmd_cd1 = "tunbug nl1"
        response1 = self.spsession.execute(cmd_cd1)
        assert_false("sp_vrf_%s" %(self.seg_id) in response1,"Adding vrf creating a kernel vrf ")
        assert_false("sp_vrf_" in response1, "Adding vrf creating a kernel vrf ")
        
        self.step.genInfo("creating a kernel vrf while associating the vrf to an interface creates the kernel vrf.")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=['lan0'], vrfs=["Red"],zones=["Default"])

        time.sleep(20)
        cmd_cd1 = "tunbug nl1"
        response1 = self.spsession.execute(cmd_cd1)
        assert_true("sp_vrf_%s" %(self.seg_id) in response1,"Adding vrf creating is not creating kernel vrf ")

        cmd_cd1 = "ip -d link show type vrf"
        response1 = self.spsession.execute(cmd_cd1)
        assert_true("sp_vrf_%s" %(self.seg_id) in response1)

        response1=self.spsession.execute("nohup tail -f /var/log/messages | grep ERR > %s &" % self.fname)
        time.sleep(30)
        self.spsession.execute("killall -9 tail")
        log = self.spsession.execute("cat %s" % self.fname)
        self.spsession.execute("rm -f %s" % self.fname)
        assert_false("tunneld.ERR" in  log,"Tunneld error seen")


        self.step.genInfo("Scenario 2: Deleting the last interface referring a vrf, should remove the vrf in kernel and there are no error logs.")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=['lan0'], vrfs=["Default"],zones=["Default"])
        time.sleep(10)
        cmd_cd1 = "ip -d link show type vrf"
        response1 = self.spsession.execute(cmd_cd1)
        assert_false(response1, "Error seen")

        cmd_cd1 = "tunbug nl1"
        response1 = self.spsession.execute(cmd_cd1)
        assert_false("sp_vrf_%s" % (self.seg_id) in response1,"Deleting interface referring a vrf, not remove the vrf in kernel")

        response1=self.spsession.execute("nohup tail -f /var/log/messages | grep ERR > %s &" % self.fname)
        time.sleep(30)
        self.spsession.execute("killall -9 tail")
        log = self.spsession.execute("cat %s" % self.fname)
        self.spsession.execute("rm -f %s" % self.fname)
        assert_false("tunneld.ERR" in  log,"Tunneld error seen")


        self.step.genInfo("Scenario 3:Deleting all segments and disable segmentation and make sure vrf is deleted in kernel and there are no error logs.")
        self.delete_segments()
        cmd_cd1 = "ip -d link show type vrf"
        response1 = self.spsession.execute(cmd_cd1)
        assert_false(response1, "Error seen")

        cmd_cd1 = "tunbug nl1"
        response1 = self.spsession.execute(cmd_cd1)
        assert_false("sp_vrf_%s" % (self.seg_id) in response1,"Deleting interface referring a vrf, not remove the vrf in kernel")

        response1=self.spsession.execute("nohup tail -f /var/log/messages | grep ERR > %s &" % self.fname)
        time.sleep(30)
        self.spsession.execute("killall -9 tail")
        log = self.spsession.execute("cat %s" % self.fname)
        self.spsession.execute("rm -f %s" % self.fname)
        assert_false("tunneld.ERR" in  log,"Tunneld error seen")


    def tearDown(self):
        try:
            applianceShellToCli(self.spsession)
            self.step.genStep('Restore all settings.')
            list(map(lambda x: x.close(), self.spsession))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)