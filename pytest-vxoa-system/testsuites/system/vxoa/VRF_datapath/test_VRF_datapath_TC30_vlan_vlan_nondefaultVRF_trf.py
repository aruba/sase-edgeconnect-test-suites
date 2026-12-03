import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC30_vlan_vlan_nondefaultVRF_trf
]
class TestVrfDatapathnondefaultVRFVLan1VLan1Trf(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56496
    Steps:
    add vlan to lan1 on both the appliances
    Set vlan1 interface with nondefault vrf on appliance A and B
    Create a route policy to send the traffic to peer through underlay tunnel
    send ping/tcp/udp traffic from tg behind appliance A to tg behind appliance B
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
            # "lan1":[
            self.appB_lan_ifaces[1]: [
                {
                    "vrf": self.all_segments[0],
                    "zone": self.default_list[0],
                    "label": self.all_lan_labels[1],
                    "ip": self.lan1_subiface_ip[1],  ## spb lan1 sub ifcae ip
                    "vlan": self.lan1_vlan[0]
                }]
        }
    def test_VRF_datapath_TC30_vlan_vlan_nondefaultVRF_trf(self):
        self.add_sub_interface(self.sp1,self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], vlan=self.lan1_vlan[0],update_dep=self.appA_params[self.appA_lan_ifaces[1]][0].copy()) #without copy zones getting updated inside update_deplyoment profile
        self.add_sub_interface(self.sp2,self.appB_lan_ifaces[1], self.lan1_subiface_ip[1], vlan=self.lan1_vlan[0],update_dep=self.appB_params[self.appB_lan_ifaces[1]][0].copy())

        underlay_tunnel_name = self.create_route_policies(self.sp1)
        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[3], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        seg_id = self.get_segment_id(segment=self.all_segments[0])
        seg = self.all_segments[0] + " (" + str(seg_id) + ")"
        priority = {"10": ["icmp", 0], "20": ["tcp", self.ports[0]], "30":["udp", self.ports[1]]}
        for rule_id,proto_port in list(priority.items()):
            expected_flow_details_sp1 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Source Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'Dest Segment',
             'value': seg
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Map Name',
             'value': 'map1'
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Priority in Map',
             'value': rule_id
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': proto_port[0]  #tcp,udp,icmp
             },
             {'section': 'General',
             'sub_section': 'Route',
             'flow_field': "Configured Tx Action",
             'value': underlay_tunnel_name
             }
            ]
            expected_flow_details_sp2 = [
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Source Segment',
                 'value': seg
                 },
                {'section': 'General',
                 'sub_section': 'Segments',
                 'flow_field': 'Dest Segment',
                 'value': seg
                 },
                {'section': 'General',
                 'sub_section': 'Route',
                 'flow_field': 'Protocol',
                 'value': proto_port[0]  # tcp,udp,icmp
                 }
            ]
            self.step.genStep("Verify Flow for %s"%proto_port[0])
            assert_true(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[3], sp=self.sp1, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp1))
            assert_true(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[3], sp=self.sp2, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp2))
    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        self.del_route_policies(self.sp1)
        self.del_sub_interface(self.sp1, self.appA_lan_ifaces[1], self.lan1_subiface_ip[0], self.lan1_vlan[0])
        self.del_sub_interface(self.sp2, self.appB_lan_ifaces[1], self.lan1_subiface_ip[1], self.lan1_vlan[0])