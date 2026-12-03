import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC49_InterVRF_multipleDNATrules_trf
]
class TestVrfDatapathInterVRFMultipleDnat(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56476
    Steps:
    Set lan0 -default vrf, lan1 -vrf1 on appliance A,lan2 -vrf2 on appliance B
        tga(tg[0])        Sp1lan0(Default)      Sp2lan0(Default)          tgb(tg[1])

        tga2(tg[2])       Sp2lan1(Red)         Sp2lan1 (Red)         tgb2(tg[3])

        tga3(tg[4])       Sp2lan2(Green)        Sp2lan2 (Green)         tgb3(tg[5])
    add two DNAT rules and security policy to allow traffic
        default VRF ---> VRF1 (Default to Red)
        default VRF --->VRF2  (Default to Green)
    Traffic tga ->tga2,  tga -> tgb3
    Verify flows
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]

    def test_VRF_datapath_TC49_InterVRF_multipleDNATrules_trf(self):
        dest_ip1 = ".".join(self.tgs[2].split(".")[:-1]) + str(".0/24")
        dest_ip2 = ".".join(self.tgs[5].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP1: %s"%dest_ip1)
        logging.info("DNAT matches IP2: %s"%dest_ip2)
        self.addIntersegment_DNAT(self.default_list[0], self.all_segments[0],dest_ip1,priority="20001")
        self.addIntersegment_DNAT(self.default_list[0], self.all_segments[1],dest_ip2,priority="20002")
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], src_segment=self.default_list[0],dst_segment=self.all_segments[0],priority='20001')
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], src_segment=self.default_list[0],dst_segment=self.all_segments[1],priority='20002')
        rule_id_seg = {"20001": self.all_segments[0], "20002": self.all_segments[1]}
        for rule_id, dstseg in list(rule_id_seg.items()):
            i = 2   #for Red seg, tg index
            if rule_id == "20002":
                i = 5   #for Green seg tg index
            self.sendallTraffic(src=self.tgs_name[0], dst=self.tgs_name[i])
            zone_id1 = self.get_zone_id_vrf(segment_name=self.default_list[0], zone_name=self.default_list[0])
            zone_id2 = self.get_zone_id_vrf(segment_name=dstseg, zone_name=self.default_list[1])
            zone_data = self.default_list[0] + " to " + self.default_list[1] + " (" + str(zone_id1) +"_"+str(zone_id2)+ ")" # Default to Default (28_31)
            src_seg_id = self.get_segment_id(segment=self.default_list[0])
            dst_seg_id = self.get_segment_id(segment=dstseg)
            src_seg = self.default_list[0] + " (" + str(src_seg_id) + ")"
            dst_seg = dstseg + " (" + str(dst_seg_id) + ")"
            vxoa_version = getApplianceVersion(self.spsession[self.sp1['name']], "full")
            is_901x = vxoa_version.startswith('9.0.1')
            nated_dest_ip = self.tgs[i]  # dest ip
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
                 'value': rule_id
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
                 'value': rule_id
                 },
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Map Name',
                 'value':  zone_data
                 }
            ]
            assert_true(self.verifyFlowDetail(src_ip=self.tgs[0], dst_ip=self.tgs[i],port=0, sp=self.sp1,multiple_details=True, expected_flow_details=expected_flow_details_sp1))
            assert_false(self.verifyFlowDetail(src_ip=self.tgs[0], dst_ip=self.tgs[i],port=0, sp=self.sp1,section='General', sub_section='Stats',flow_field="Outbound Ratio", value=''))
            assert_false(self.verifyFlowDetail(src_ip=self.tgs[0], dst_ip=self.tgs[i],port=0, sp=self.sp1,section='General', sub_section='Stats',flow_field="Inbound Ratio", value=''))
            self.abortTraffic()

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.default_list[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],action="deny",
                                   src_segment=self.default_list[0], dst_segment=self.all_segments[0], priority='20001')
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1],action="deny",
                                   src_segment=self.default_list[0], dst_segment=self.all_segments[1], priority='20002')