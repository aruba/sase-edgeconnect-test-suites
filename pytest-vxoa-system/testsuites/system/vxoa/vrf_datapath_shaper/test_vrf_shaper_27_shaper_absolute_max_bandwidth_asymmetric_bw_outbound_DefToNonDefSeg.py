import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_shaper_VRF,
    pytest.mark.test_vrf_shaper_27_shaper_absolute_max_bandwidth_asymmetric_bw_outbound_DeftoNonDefSeg
]
class Testvrfshaper27shaperabsolutemaxbandwidthasymmetricbwoutboundDeftoNonDefSeg(SystemVxoaVrfShaperTemp, TestCase):
    """
    VXOA-58519: Verify Absolute Max BW with asymmetric BW on interface. (Outbound Shaper)

    author: Natasha
    """
    """
    TCP flows go to default pt in wan0 shaper; it's not shaped to interface bw (10M), 
    it's shaped to total passthrough bw (20M on the wan0 shaper page). The reason is, 
    default pt tunnel is not tied to any interface. UDP flows go to interface pt tunnel 
    in wan0 shaper; it's shaped to interface bw (10M) because this tunnel is tied to 
    interface wan0. Hope this helps clarify things.
    """
    def init(self):
        self.max_bw = 20000
        self.interface_max_bw = 10000
        self.tc = ['1', '2', '3', '4', '5']
        self.prio = ['1', '2', '3', '4', '5']
        self.max_bw_pc = [100, 100, 10, 80, 50]
        self.max_bw_abs = [3500, 3000, 4000, 2000, 2500]
        self.min_bw_pc = [100, 100, 100, 100, 100]
        self.update_deployment_profile_vrf(self.sps[0], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Red"], zones=["Default"])
        self.update_deployment_profile_vrf(self.sps[1], only_vrf_update=True, interfaces=[self.drive_data["apply_vrf_interface"][1]], vrfs=["Default"], zones=["Default"])
        self.step.genStep("Add DNAT rule")
        self.addIntersegment_DNAT(src_segment="Red", dst_segment="Default", dst_ip=self.flow_dst_ip1)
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
        bw4 = self.interface_max_bw - bw1 - bw2 -bw3 #1500
        bw5 = 0 #0

        self.exp_bw = [bw1, bw2, bw3, bw4, bw5, self.interface_max_bw]

    def test_vrf_shaper_27_shaper_absolute_max_bandwidth_asymmetric_bw_outbound_DeftoNonDefSeg(self):
        self.tunnel_name = self.createPasshthroughTunnel('no_encap')
        self.createRoutePolicy()

        self.systemVxoaVrfShaperTemp()

        src_seg = "Red" + " (" + str(self.get_segment_id(segment="Red")) + ")"

        dst_seg = "Default" + " (" + str(self.get_segment_id(segment="Default")) + ")"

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
             }
        ]
        time.sleep(30)
        self.step.genStep("Verifying flows")
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5781',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='1503',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='5631',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='2401',
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sps[0], port='6647',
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