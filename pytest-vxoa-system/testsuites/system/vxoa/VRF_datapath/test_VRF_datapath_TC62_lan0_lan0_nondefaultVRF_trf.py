import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC62_lan0_lan0_nondefaultVRF_trf
]
class TestVrfDatapathDefaultAndnondefaultVRFLan0Lan0Trf(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-
    Steps:
    Set lan0 interface with default vrf on appliance A and B
    Create a route policy to send the traffic to peer through underlay tunnel
    send ping/tcp/udp traffic from tg behind appliance A to tg behind appliance B
    Verify Flow

    Change seg on lan0 of appliance A and B to non default and send traffic and verify the flow

    author: D.Daneswari
    """
    def init(self):
        self.tg_info = {"src_tg_name":self.tgs_name[0],
                        "dst_tg_name":self.tgs_name[1],
                        "src_tg_ip":self.tgs[0],
                        "dst_tg_ip":self.tgs[1]}
    def test_VRF_datapath_TC62_lan0_lan0_nondefaultVRF_trf(self):
        underlay_tunnel_name = self.create_route_policies(self.sp1)
        for segment in ["Default", self.all_segments[0]]:
            self.sendallTraffic(src=self.tg_info["src_tg_name"], dst=self.tg_info["dst_tg_name"], tcp_ports=self.ports[:1],
                                udp_ports=self.ports[-1:])
            seg_id = self.get_segment_id(segment=segment)
            seg = segment + " (" + str(seg_id) + ")"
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
                assert_true(self.verifyFlowDetail(src_ip=self.tg_info["src_tg_ip"], dst_ip=self.tg_info["dst_tg_ip"], sp=self.sp1, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp1))
                assert_true(self.verifyFlowDetail(src_ip=self.tg_info["src_tg_ip"], dst_ip=self.tg_info["dst_tg_ip"], sp=self.sp2, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp2))
            self.abortTraffic()
            if segment == "Default":
                #set lan0 of app A and B to non default seg.
                self.update_deployment_profile_vrf(self.sp1, label_update=False, zone_update=False,
                                                   interfaces=[self.appA_lan_ifaces[0]],
                                                   vrfs=[self.all_segments[0]])
                self.update_deployment_profile_vrf(self.sp2, label_update=False, zone_update=False,
                                                   interfaces=[self.appB_lan_ifaces[0]],
                                                   vrfs=[self.all_segments[0]])
                time.sleep(100)

    def tearDown(self):
        #delete route policy
        self.abortTraffic()
        # Revert deployment settings
        # set lan0 of app A and B to default seg.
        self.update_deployment_profile_vrf(self.sp1, label_update=False, zone_update=False,
                                           interfaces=[self.appA_lan_ifaces[0]],
                                           vrfs=["Default"])
        self.update_deployment_profile_vrf(self.sp2, label_update=False, zone_update=False,
                                           interfaces=[self.appB_lan_ifaces[0]],
                                           vrfs=["Default"])
        self.del_route_policies(self.sp1)
