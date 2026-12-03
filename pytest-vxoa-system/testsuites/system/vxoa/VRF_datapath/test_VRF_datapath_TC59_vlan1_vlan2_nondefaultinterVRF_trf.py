import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC59_vlan1_vlan2_nondefaultinterVRF_trf
]
class TestVrfDatapathnondefaultInterVRFVLan1VLan2Trf(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56507
    Steps:
    add vlan to lan1 on applianceA
    add vlan to lan2 on applianceB
    Set vlan interface with nondefault vrf on appliance A and B(VRF1, VRF2)
    add DNAT rule and security policy to allow traffic
    ping from tg behind appliance A to tg behind appliance B
    Verify Flow
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.appA_params = {
            "appliance":self.sp1,
           # "lan1":[
            self.appA_lan_ifaces[1]:[
                {
                "vrf":self.all_segments[0],
                "zone": self.default_list[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan1_subiface_ip[0],   # spa lan1 sub ifcae ip
                "vlan": self.lan1_vlan[0]
            }]
        }
        self.appB_params = {
            "appliance": self.sp2,
            # "lan2":[
            self.appB_lan_ifaces[2]: [
                {
                    "vrf": self.all_segments[1],
                    "zone": self.default_list[0],
                    "label": self.all_lan_labels[2],
                    "ip": self.lan2_subiface_ip[1],  ## spb lan1 sub ifcae ip
                    "vlan": self.lan2_vlan[0]
                }]
        }
    def test_VRF_datapath_TC59_vlan1_vlan2_nondefaultinterVRF_trf(self):
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], vlan=self.lan1_vlan[0],update_dep=self.appA_params[self.appA_lan_ifaces[1]][0].copy()) #without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sp2,self.appB_lan_ifaces[2], self.lan2_subiface_ip[1], vlan=self.lan2_vlan[0],update_dep=self.appB_params[self.appB_lan_ifaces[2]][0].copy())
        dest_ip = ".".join(self.tgs[5].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP: %s" % dest_ip)
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1], dest_ip, priority="20001")
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[5])

        zone_id1 = self.get_zone_id_vrf(segment_name=self.all_segments[0], zone_name=self.default_list[0])
        zone_id2 = self.get_zone_id_vrf(segment_name=self.all_segments[1], zone_name=self.default_list[1])
        zone_data = self.default_list[0] + " to " + self.default_list[1] + " (" + str(zone_id1) + "_" + str(
            zone_id2) + ")"  # Default to Default (28_31)
        src_seg_id = self.get_segment_id(segment=self.all_segments[0])
        dst_seg_id = self.get_segment_id(segment=self.all_segments[1])
        src_seg = self.all_segments[0] + " (" + str(src_seg_id) + ")"
        dst_seg = self.all_segments[1] + " (" + str(dst_seg_id) + ")"
        vxoa_version = getApplianceVersion(self.spsession[self.sp1['name']], "full")
        is_901x = vxoa_version.startswith('9.0.1')
        nated_dest_ip = self.tgs[5] #dest ip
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
             'value': zone_data
             }
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[5], sp=self.sp1, port=0, multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_false(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[5], sp=self.sp1, port=0,section='General', sub_section='Stats',flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[5], sp=self.sp1, port=0,section='General', sub_section='Stats',flow_field="Inbound Ratio", value='' ))
    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], self.lan1_vlan[0])
        self.del_sub_interface(self.sp2, self.appB_lan_ifaces[2], self.lan2_subiface_ip[1], self.lan2_vlan[0])
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')