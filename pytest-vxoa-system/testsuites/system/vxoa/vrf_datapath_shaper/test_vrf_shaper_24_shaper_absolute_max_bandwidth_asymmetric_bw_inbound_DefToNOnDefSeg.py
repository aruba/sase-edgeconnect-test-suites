import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_24_shaper_absolute_max_bandwidth_asymmetric_bw_inbound_DefToNOnDefSeg
]
class Testvrfshaper24shaperabsolutemaxbandwidthasymmetricbwinboundDefToNOnDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58516: Verify Absolute Max BW with asymmetric BW on interface. (Inbound Shaper)
    Default to non-default Segment.

    author: Natasha
    """
    """
    VXOA-48243: Inbound traffic wasn't shaped to interface inbound bandwidth
    Zhigang: Hi Ying Zhang Interface bw (wan0 10M) is used in default shaper only. 
             Interface shapers don't use that; they use their shaper total bw. In 
             this test, the inbound interface wan0 shaper total bw was configured 
             to 20Mbps. The tc1-5 throughputs look good, they are working as designed 
             based on total 20M. To get the desired output, you can change inbound 
             wan0 shaper bw to 10M on the shaper page.
    Ying:    Zhigang Yin Thanks for your clarification. I re-tested as per your 
             instruction - use the default shaper (Total Wan) with max bw 20M, in 
             order to make the interface inbound bw(10M) take effect. And don't 
             change the other settings. The TCs throughput is allocated based on 
             20M, I know this works as expected. However, the following result is 
             still the same, the total throughput still exceeds the limit of interface 
             inbound bw(10M) configured in Deployment.
             I also tested with outbound shaper with similar settings. It works. 
             The total throughput is limited within 10M.
    Zhigang: Hi Ying Zhang sorry I forgot to mention that inbound shapers don't 
             look at interface inbound bw; they look at total inbound bw and 
             nothing else. Only outbound default shaper looks at Interface bw (outbound).
    """
    def init(self):
        self.protocol = 'tcp'
        self.direction = 'inbound'
        self.max_bw = 20000
        self.interface_max_bw = 10000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.flow_src_ip1)
        time.sleep(30)
        self.step.genStep("Add FWZ rule")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Default", dst_segment="Red", action="allow")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Red", dst_segment="Default", action="allow")
        time.sleep(30)

    def getOtherBw(self):
        bw = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.tunnel_name, "filter": "0"}, self.sps[0])
        return [bw]

    def getExpBW(self):
        bw1 = min(self.max_bw * self.max_bw_pc[0] / 100, self.max_bw_abs[0]) #3500
        bw2 = min(self.max_bw * self.max_bw_pc[1] / 100, self.max_bw_abs[1]) #3000
        bw3 = min(self.max_bw * self.max_bw_pc[2] / 100, self.max_bw_abs[2]) #2000
        bw4 = min(self.max_bw * self.max_bw_pc[3] / 100, self.max_bw_abs[3]) #2000
        bw5 = min(self.max_bw * self.max_bw_pc[4] / 100, self.max_bw_abs[4]) #2500

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, bw1+bw2+bw3+bw4+bw5]

    def createRoutePolicy(self):
        deleteRoutePolicies(self.spsessions[0])
        self.spsessions[0].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[0].execute("route-map map1 10 set tunnel %s" % self.tunnel_name)
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute("route-map map1 10 match protocol ip any any")
        self.spsessions[1].execute("route-map map1 10 set tunnel %s" % self.tunnel_name)

    def test_vrf_shaper_24_shaper_absolute_max_bandwidth_asymmetric_bw_inbound_DefToNOnDefSeg(self):
        self.tunnel_name = self.createPasshthroughTunnel('no_encap')
        self.createRoutePolicy()

        self.systemVxoaVrfShaperTemp()


        dst_seg = src_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"

        expected_flow_details = [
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
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.tunnel_name
             }
        ]
        time.sleep(30)
        self.step.genStep("Verifying flows on Applinace ECVA")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_src_ip1, sp=self.sps[0], port='5781',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_src_ip1, sp=self.sps[0], port='1503',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_src_ip1, sp=self.sps[0], port='5631',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_src_ip1, sp=self.sps[0], port='2401',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_src_ip1, sp=self.sps[0], port='6647',
                                          multiple_details=True, expected_flow_details=expected_flow_details))


        dst_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"
        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"

        expected_flow_details = [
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
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': self.tunnel_name
             }
        ]
        time.sleep(30)
        self.step.genStep("Verifying flows on Applinace ECVB")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[1], port='5781',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[1], port='1503',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[1], port='5631',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[1], port='2401',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[1], port='6647',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])

        self.step.genStep("Reset DNAT rule")
        self.deleteIntersegment_DNAT(segment="Red")
        time.sleep(30)
        self.step.genStep("Reset FWZ rule")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default",
                                   src_segment="Red", dst_segment="Default", action="deny")
        time.sleep(30)
        self.addSecurityPolicy_vrf(src_zone=self.drive_data['all_zones'][0], dst_zone=self.drive_data['all_zones'][0],
                                   src_segment="Default", dst_segment="Red", action="deny")
        time.sleep(30)

    def restore(self):
        self.interface_max_bw = self.max_bw
        deleteRoutePolicies(self.spsessions[0])
        deleteTunnel(self.spsessions)