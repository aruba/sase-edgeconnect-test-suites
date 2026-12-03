import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_flow_page_changes,
    pytest.mark.test_VRF_flow_page_TC7_lan1_lan2_nondefaultInterVRF_trf
]
class TestVrfFlowPageNondefaultInterVRFLan1Lan2(SystemVrfDatapathTemp, TestCase):
    """
    GMS-19698
    Steps:
    Set lan1 -vrf1 on appliance A,lan2 -vrf2 on appliance B
    Add a label and firewall zone to lan interfaces on both sides
    add DNAT rule and security policy to allow traffic
    Verify flows
    author: srajappa
    """
    def init(self):
        self.default_list = ["Default", "Default"]

    def test_VRF_flow_page_TC7_lan1_lan2_nondefaultInterVRF_trf(self):
        dest_ip = ".".join(self.tgs[5].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP: %s"%dest_ip)
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1],dest_ip,priority="20001")
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], src_segment=self.all_segments[0],dst_segment=self.all_segments[1],priority='20001')
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[5])
        zone_id1 = self.get_zone_id_vrf(segment_name=self.all_segments[0], zone_name=self.default_list[0])
        zone_id2 = self.get_zone_id_vrf(segment_name=self.all_segments[1], zone_name=self.default_list[1])
        zone_data = self.default_list[0] + " to " + self.default_list[1] + " (" + str(zone_id1) +"_"+str(zone_id2)+ ")" # Default to Default (28_31)
        src_seg_id = self.get_segment_id(segment=self.all_segments[0])
        dst_seg_id = self.get_segment_id(segment=self.all_segments[1])
        src_seg = self.all_segments[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.all_segments[1] + " (" + str(dst_seg_id) + ")"
        vxoa_version = getApplianceVersion(self.spsession[self.sp1['name']], "full")
        is_901x = vxoa_version.startswith('9.0.1')
        nated_dest_ip = self.tgs[5] #dest ip
        if is_901x:
            nated_dest_ip = "None"
        out = self.GetFlowWithVrfId1(src=self.tgs[2], dst=self.tgs[5], port=0, netpk=self.nepks[1], protocol="icmp",vrf1=src_seg_id, vrf2=dst_seg_id)
        logger.info(out[0]["General"]["Segments"][0])
        assert_true(self.all_segments[0] in out[0]["General"]["Segments"][0]["Source Segment"])
        assert_true(self.all_segments[1] in out[0]["General"]["Segments"][1]["Dest Segment"])
        self.beyond9600 = compareApplianceVersion(self.spsession[self.sp1['name']], (lab_credentials.get('ip_0444')))
        if not self.beyond9600:
            assert_true(nated_dest_ip in out[0]["General"]["Segments"][3]['NATed Dest IP'])

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')