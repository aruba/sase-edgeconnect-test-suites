import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC44_lan0_lan1_nondefaultInterVRF_disable_DNATrule_trf
]
class TestVrfDatapathNondefaultInterVRFLan1Lan2DisableDnat(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56505
    Steps:
    Set lan1 -vrf1,lan2 -vrf2, non default vrfs on appliance A
    add DNAT rule to allow traffic without destination IP translation and disable the rule
    Verify flows
    author: D.Daneswari
    """
    def init(self):
        pass

    def test_VRF_datapath_TC44_lan0_lan1_nondefaultInterVRF_disable_DNATrule_trf(self):
        dest_ip = ".".join(self.tgs[4].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP: %s"%dest_ip)
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1],dest_ip,priority="20001",enable=False)
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default", src_segment=self.all_segments[0],dst_segment=self.all_segments[1],priority='20001')
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[4])
        src_seg_id = self.get_segment_id(segment=self.all_segments[0])
        dst_seg_id = self.get_segment_id(segment=self.all_segments[1])
        src_seg = self.all_segments[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.all_segments[1] + " (" + str(dst_seg_id) + ")"
        expected_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': src_seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': dst_seg
             }]
        assert_false(
            self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[4],port=0, sp=self.sp1,multiple_details=True,expected_flow_details=expected_flow_details_sp1))

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')