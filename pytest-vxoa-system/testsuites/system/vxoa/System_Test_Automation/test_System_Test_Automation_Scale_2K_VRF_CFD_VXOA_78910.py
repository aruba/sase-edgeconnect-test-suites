import time
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.system_test_scale_automation,
    pytest.mark.test_system_test_automation_scale_2K_VRF_CFD_VXOA_78910
]
class TestSystemTestAutomationScale2KVrfCFDVXOA78910(SystemVxoaSystemTestAutomationTemp,TestCase):
    """
    VXOA-: CFDVXOA78910
    Test case to scale 2k supported vrf segments (Default + 1999 segments) and observed if any crash is seen.
    Steps:
    1.Initializes the test setup, including loading drive data, setting up testbed parameters, and establishing appliance sessions.
    2.Configures the maximum supported VRFs and adds VRF segments.
    3.Waits for some time to push VRFs to appliances.
    4.Verifies that the segments are pushed to the appliances.
    5.Tear down the test by deleting the VRF segments, disabling VRF.
    6.Verifying the crash is already there as part of all test cases.
    """

    def init(self):
        pass

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.step.genStep("Started Initial setup")
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.tb_params = ApMgmGlobals.getTestbed().testbed['parameters']
        self.vrf_count = 2000
        logger.info(f"{self.vrf_count}")
        self.segments_list=["vrf"+str(x) for x in range(1,self.vrf_count)]  #VRF1 to VRF1999
        self.gmsrest= GmsRest()
        self.sps_name = self.drive_data['appliance']
        self.sp1 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][0])
        self.sp1_ses=ApplianceSession(self.sp1)
        self.sp2 = ApMgmGlobals.getApplianceByIndex(self.drive_data['appliance'][1])
        self.sp2_ses = ApplianceSession(self.sp2)
        self.spsessions=[self.sp1_ses,self.sp2_ses]
        self.sps=[self.sp1,self.sp2]
        self.netpk1 = self.gmsrest.getAppliancesNepk(self.sp1['name'])
        self.netpk2 = self.gmsrest.getAppliancesNepk(self.sp2['name'])
        self.nepks=[self.netpk1,self.netpk2]

    def test_system_test_automation_scale_2K_VRF_CFD_VXOA_78910(self):
        self.step.genStep("Test case to configure max supported vrf's")
        self.enable_vrf()
        self.add_segments_custom(self.segments_list)
        time.sleep(60)
        self.vrf_id_list = self.get_all_segment_id()
        assert_true(len(self.vrf_id_list) == self.vrf_count, f"VRF count is not matching to {self.vrf_count}")
        self.step.genStep("Wait for some time to push VRFs to appliances")
        time.sleep(300)
        self.step.genStep("Verify segments are pushedd to appliances")
        configured_id=self.get_app_seg_list(self.spsessions[0])
        assert_equal(configured_id,self.vrf_count, "VRF count is not matching to configured count")
        self.step.genStep("Wait for some time to check if any crash would come")
        time.sleep(600)

    def add_segments_custom(self,segments):
        """
        Add VRF segments one by one without waiting in between.
        """
        self.step.genStep("Adding VRF segments")
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] is False:
            self.enable_vrf()  # you should not add segments without enabling vrf
        existing_segments = self.get_segments(detail=False)
        if len(existing_segments) > 1:
            self.delete_segments()
        if segments is None:
            segments = self.all_segments
        for seg in segments:
            segment_data = {"name": seg}
            self.step.genInfo("Adding segment %s" % seg)
            postGmsRestSession(GmsRestURL.VRF_SEGMENTS, segment_data)
        self.step.genInfo("All VRF segments added")


    def tearDown(self):
        try:
            self.step.genStep("TearDown started for VRF2k segments")
            self.delete_vrf_segments()
            self.disable_vrf()
            self.after()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
