import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.gmsrestsession import *

pytestmark = [
    pytest.mark.VRF_datapath,
    pytest.mark.test_VRF_datapath_TC33_lans_nondefaultinterVRF_auto_opt_trf
]
class TestVrfDatapathNondefaultInterVRFLan1Lan2AutoOpt(SystemVrfDatapathTemp, TestCase):
    """
    VXOA-56499
    Steps:
    Set lan1,lan2 interfaces with non default vrfs on appliance A
    add label and firewall zone to interfaces.
    Create auto-opt policy to match, icmp,tcp,udp.
    send and verify flows.
    author: D.Daneswari
    """
    def init(self):
        self.default_list = ["Default", "Default"]

    def test_VRF_datapath_TC33_lans_nondefaultinterVRF_auto_opt_trf(self):
        self.create_auto_opt_route_policies(self.sp1)
        dest_ip = ".".join(self.tgs[4].split(".")[:-1]) + str(".0/24")
        logging.info("DNAT matches IP: %s"%dest_ip)
        self.addIntersegment_DNAT(self.all_segments[0], self.all_segments[1],dest_ip,priority="20001")
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], src_segment=self.all_segments[0],dst_segment=self.all_segments[1],priority='20001')

        self.sendallTraffic(src=self.tgs_name[2], dst=self.tgs_name[4], tcp_ports=self.ports[:1],
                            udp_ports=self.ports[-1:])
        src_seg_id = self.get_segment_id(segment=self.all_segments[0])
        dst_seg_id = self.get_segment_id(segment=self.all_segments[1])
        src_seg = self.all_segments[0 ]+ " (" + str(src_seg_id) + ")"
        dst_seg = self.all_segments[1] + " (" + str(dst_seg_id) + ")"
        priority = {"10": ["icmp", 0], "20": ["tcp", self.ports[0]], "30":["udp", self.ports[1]]}
        for rule_id,proto_port in list(priority.items()):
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
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Map Name',
             'value': 'map1'
            },
            {'section': 'Optimization',
             'sub_section': 'Optimization',
             'flow_field': 'Priority in Map',
             'value': rule_id
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': proto_port[0]  #tcp,udp,icmp
             }
            ]
            self.step.genStep("Verify Flow for %s"%proto_port[0])
            assert_true(self.verifyFlowDetail(src_ip=self.tgs[2], dst_ip=self.tgs[4], sp=self.sp1, port=proto_port[1], multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def tearDown(self):
        self.abortTraffic()
        self.deleteIntersegment_DNAT(segment=self.all_segments[0])
        self.addSecurityPolicy_vrf(policy=None, src_zone=self.default_list[0], dst_zone=self.default_list[1], action="deny",
                                   src_segment=self.all_segments[0], dst_segment=self.all_segments[1], priority='20001')
        self.del_auto_opt_route_policies(self.sp1)