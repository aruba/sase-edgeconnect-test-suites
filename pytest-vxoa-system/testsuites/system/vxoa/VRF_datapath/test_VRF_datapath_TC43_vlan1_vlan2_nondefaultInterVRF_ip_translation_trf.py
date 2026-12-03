import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC43_vlan1_vlan2_nondefaultInterVRF_ip_translation_trf
]
class TestVrfDatapathNondefaultInterVRFVLan1VLan2DnatIP(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56504
    Steps:
    Set vlan1 -vrf1,vlan2 -vrf2, non default vrfs on appliance A
    add DNAT rule to allow traffic destination IP translation
        tga(tg[0])          Sp1lan0(Default)         Sp2lan0         tgb(tg[1])

        tga2(tg[2])     ->   Sp2vlan1(Red)       Sp2lan1         tgb2(tg[3])
                                    |
        tga3(tg[4])     <-   Sp2vlan2(Green)       Sp2lan2         tgb3(tg[5])
        * Add DNAT rule to allow trf from Red to Green and translate IP (tgb ip to tga3 ip)
        * ping from tga2_ip to tgb_ip, but translated tgb ip to tga3
        * So in flows dest IP should be tga3 ip which is NATed IP.
    Verify flows
    Not verifying DNAT details under NAT tab in flow details because of BugID: GMS-17757
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]
        self.params = {
            "appliance":self.sp1,
           # "lan1":[
            self.appA_lan_ifaces[1]:[
                {
                "vrf":self.all_segments[0], #Red
                "zone": self.default_list[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan1_subiface_ip[0], #spa lan1 sub iface ip.
                "vlan": self.lan1_vlan[0]
            }],
            self.appA_lan_ifaces[2]:[{
                "vrf": self.all_segments[1], #Green
                "zone": self.default_list[1],
                "label": self.all_lan_labels[2],
                "ip": self.lan2_subiface_ip[0], #spa lan2 sub iface ip
                "vlan": self.lan2_vlan[0]
            }],
        }
    def test_VRF_datapath_TC43_vlan1_vlan2_nondefaultInterVRF_ip_translation_trf(self):
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], vlan=self.lan1_vlan[0],update_dep=self.params[self.appA_lan_ifaces[1]][0].copy())
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[2], self.lan2_subiface_ip[0], vlan=self.lan2_vlan[0],update_dep=self.params[self.appA_lan_ifaces[2]][0].copy())
        #match_ip(tgb ip) trancelate to translate_ip(tga3 ip)
        match_ip = ".".join(self.tgs[1].split(".")[:-1]) + str(".0/24")
        translate_ip = ".".join(self.tgs[4].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches dest IP: %s, translated dest IP %s"%(match_ip,translate_ip))
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1],match_ip,trans_dst_ip=translate_ip, priority="20001")
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default", src_segment=self.all_segments[0],dst_segment=self.all_segments[1],priority='20001')
        #ping tga2 to tgb(but tgb translated to tga3 so verify flow with tga3 as dest ip)
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[1])
        zone_id1 = self.get_zone_id_vrf(segment_name=self.all_segments[0], zone_name=self.default_list[0])
        zone_id2 = self.get_zone_id_vrf(segment_name=self.all_segments[1], zone_name=self.default_list[1])
        zone_data = self.default_list[0] + " to " + self.default_list[1] + " (" + str(zone_id1) +"_"+str(zone_id2)+ ")" # Default to Default (28_31)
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
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': '20001'
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Dest IP',
             'value': self.tgs[1] #will be tgb IP, because tgb ip translated to tga3 IP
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

        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], self.lan1_vlan[0])
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[2], self.lan2_subiface_ip[0], self.lan2_vlan[0])
        #revert securitypolicy
        self.addSecurityPolicy_vrf(policy=None, src_zone="Default", dst_zone="Default",action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')