import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC1_nondefaultInterVRF_trf
]
class TestVrfFlowPageNondefaultInterVRF(SystemVrfDatapathTemp, TestCase):
    """
     GMS-19692
    Steps:
    Set lan1 -vrf1,lan2 -vrf2, non default vrfs on appliance A
    add DNAT rule to allow traffic without destination IP translation
    Verify flows
    author: shankar rajappa
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.tg_info = {"src_tg_name":self.tgs_name[2],
                        "dst_tg_name":self.tgs_name[4],
                        "src_tg_ip":self.tgs[2],
                        "dst_tg_ip":self.tgs[4]}

    def test_VRF_flow_page_TC1_nondefaultInterVRF_trf(self):
        dest_ip = ".".join(self.tgs[4].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP: %s"%dest_ip)
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1],dest_ip,priority="20001")
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], src_segment=self.all_segments[0],dst_segment=self.all_segments[1],priority='20001')
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[4])
        zone_id1 = self.get_zone_id_vrf(segment_name=self.all_segments[0], zone_name=self.default_list[0])
        zone_id2 = self.get_zone_id_vrf(segment_name=self.all_segments[1], zone_name=self.default_list[1])
        zone_data = self.default_list[0] + " to " + self.default_list[1] + " (" + str(zone_id1) +"_"+str(zone_id2)+ ")" # Default to Default (28_31)
        src_seg_id = self.get_segment_id(segment=self.all_segments[0])
        dst_seg_id = self.get_segment_id(segment=self.all_segments[1])
        src_seg = self.all_segments[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.all_segments[1] + " (" + str(dst_seg_id) + ")"
        vxoa_version = getApplianceVersion(self.spsession[self.sp1['name']], "full")
        is_901x = vxoa_version.startswith('9.0.1')
        nated_dest_ip = self.tgs[4] #dest ip
        out=self.GetFlowWithVrfId1(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],netpk=self.nepks[1],protocol="icmp",vrf1=src_seg_id,vrf2=dst_seg_id,zone1=zone_id1,zone2=zone_id2)
        #out1=self.GetFlowWithVrfId(src=self.tg_info["src_tg_ip"], dst=self.tg_info["dst_tg_ip"],netpk=self.nepks[1],protocol="icmp",vrf1=self.all_segments[0],vrf2=self.all_segments[1])
        logger.info(out[0]["General"]["Segments"][0])
        assert_true(self.all_segments[0] in out[0]["General"]["Segments"][0]["Source Segment"])
        assert_true(self.all_segments[1] in out[0]["General"]["Segments"][1]["Dest Segment"])
        self.beyond9600 = compareApplianceVersion(self.spsession[self.sp1['name']], (lab_credentials.get('ip_0444')))
        if not self.beyond9600:
            assert_true(nated_dest_ip in out[0]["General"]["Segments"][3]["NATed Dest IP"])

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')