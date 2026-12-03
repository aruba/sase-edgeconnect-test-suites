import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC40_nondefaultInterVRF_trf
]
class TestVrfDatapathNondefaultInterVRF(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56502
    Steps:
    Set lan1 -vrf1,lan2 -vrf2, non default vrfs on appliance A
    add DNAT rule to allow traffic without destination IP translation
    Verify flows
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]

    def test_VRF_datapath_TC40_nondefaultInterVRF_trf(self):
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
        # VXOA-77499 WAD nated_dest_ip would be none
        if is_901x or vxoa_version >= (lab_credentials.get('ip_0444')):
            nated_dest_ip = "None"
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
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': '20001'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Dest IP',
             'value': nated_dest_ip
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Priority in Map',
             'value': "20001"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value':  zone_data
             }
        ]
        assert_true(
            self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[4],port=0, sp=self.sp1,multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')