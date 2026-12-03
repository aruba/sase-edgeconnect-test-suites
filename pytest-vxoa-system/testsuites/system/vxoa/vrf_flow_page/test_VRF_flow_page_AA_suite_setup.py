import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_AA_suite_setup
]
class TestVrfDatapathSuiteSetup(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19691
    Initial TB state.
        tga(tg[0])        Sp1lan0(Default)      Sp2lan0(Default)          tgb(tg[1])

        tga2(tg[2])       Sp2lan1(Red)         Sp2lan1 (Red)         tgb2(tg[3])

        tga3(tg[4])       Sp2lan2(Green)        Sp2lan2 (Green)         tgb3(tg[5])

    It will make the TB in default state:
    Add two non default segments (Red, Green (csv file "all_segments"))
    lan0 in default seg,zone on both appliances.
    lan1 in non default seg(Red), default zone on both appliances.
    lan2 in non default seg(Green), default zone on both appliances.
    Enable subnet sharing for all VRFs
    Create a BIO.
    author: srajappa
    """
    def init(self):
        self.default_list = ["Default", "Default", "Default"]
        #lan0 -Default, lan1 -Red, lan2 Green
        self.segs = ["Default",self.all_segments[0], self.all_segments[1]]
    def test_VRF_flow_page_AA_suite_setup(self):
        self.add_segments(self.all_segments)
        segments = self.get_segments()
        self.step.genInfo("Available segments: %s" % segments)
        assert_true(all(seg in [seg_details['name'] for seg_details in segments] for seg in self.all_segments), "Unable to find added segments")
        self.update_deployment_profile_vrf(self.sp1,label_update=True,zone_update=True, interfaces=self.appA_lan_ifaces,
                                           vrfs=self.segs, zones=self.default_list, labels=self.all_lan_labels)
        self.update_deployment_profile_vrf(self.sp2,label_update=True,zone_update=True, interfaces=self.appB_lan_ifaces,
                                           vrfs=self.segs, zones=self.default_list, labels=self.all_lan_labels)
        #create BIO
        self.createBIO()
        self.applyBIO(sps=[self.sp1, self.sp2])
        self.enableSubnetSharing_vrf(self.sps)
