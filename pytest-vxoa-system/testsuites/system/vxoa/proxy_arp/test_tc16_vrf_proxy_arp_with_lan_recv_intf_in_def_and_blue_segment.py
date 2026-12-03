import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc16_vrf_proxy_arp_with_lan_recv_intf_in_def_and_blue_segment
]
class TestTc16VrfProxyARPWithLanRecvIntfInDefAndBlueSegment(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check proxy ARP functionality on lan interface with Red and Blue segment using interface name
    1. Check State of proxy ARP - disabled by default
    2. Configure tg IPs and interface IPs like below
       tga - <redacted-ip>/28
       lan0 - <redacted-ip>/28
       tga2 - <redacted-ip>/28
       lan1 - <redacted-ip>/28
    3. Add tg route in tga2 to reach the network <redacted-ip>/28 via lan1
       route add -net <redacted-ip> netmask 255.255.255.240 gw <redacted-ip> dev eth1
    4. Change the mask of tga to /24
    5. ping tga2 IP, ping should fail
    6. Check arp entry for tga2 IP, arp should fail
    7. Enable proxy-arp
    8. ping tga2 IP, ping should succeed
    9. Check arp entry for tga2 IP, arp entry should show lan0 MAC for tga2 IP
    10. Now change the lan1 (recv) interface from Default segment to Blue segment and repeat ping and ARP test
    11. Again revert back the lan1 interface from Blue to Default segment and repeat ping and ARP test
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def init(self):
        self.traffic_src1 = self.traffic_src[0]
        self.traffic_dst1 = self.traffic_dst[0]
        self.target_ip = self.drive_data['flow_dst_ip'][0]
        self.sp1_lan0_mac = self.get_mac_from_interface(sp=self.sp1, interface=self.apply_vrf_interface[0])
        self.zones = ["Default"]
        self.vrfs_1 = ["Default", "red", "blue"]
        self.src_segment = self.vrfs_1[1]
        self.dst_segment = self.vrfs_1[0]

    def test_tc16_vrf_proxy_arp_with_lan_recv_intf_in_def_and_blue_segment(self):
        self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[0]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[0]))

        self.step.genStep("Update {} and {} interface IPs and mask and in Red segment".format(self.apply_vrf_interface[0], self.apply_vrf_interface[1]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[0], self.apply_vrf_interface[1]],
                                           vrfs=[self.apply_vrf_segments[1], self.apply_vrf_segments[0]],
                                           all_update=False, ip_update=True, zone_update=True, ips=[self.proxy_ip[1], self.proxy_ip[2]],
                                           mask=[self.proxy_mask[3], self.proxy_mask[3]])
        self.step.genStep("Update tga IP and mask")
        self.change_tg_ip_mask(tg=self.traffic_src1, interface=self.apply_vrf_interface[7], orig_ip=self.orig_ip[0], new_ip=self.proxy_ip[0], orig_mask=self.proxy_mask[0], new_mask=self.proxy_mask[1], ip_change=True, mask_change=True)
        self.step.genStep("Update tga2 IP and mask")
        self.change_tg_ip_mask(tg=self.traffic_dst1, interface=self.apply_vrf_interface[7], orig_ip=self.orig_ip[3], new_ip=self.proxy_ip[3], orig_mask=self.proxy_mask[0], new_mask=self.proxy_mask[1], ip_change=True, mask_change=True)
        self.add_tg_route(tg=self.traffic_dst1, target_network=self.proxy_nw[0], mask=self.proxy_mask[1], gw=self.proxy_ip[2], dev=self.apply_vrf_interface[7])
        self.step.genStep("Update tga mask as {}".format(self.proxy_mask[0]))
        self.change_tg_ip_mask(tg=self.traffic_src1, interface=self.apply_vrf_interface[7], orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0], mask_change=True)
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[1], dst_segment=self.vrfs_1[0], dst_ip=self.proxy_nw[1])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[0], action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0], ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify there are no flows in ECVA")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0]))

        self.step.genStep("Check that ARP entry is not generated for tga2 IP")
        assert_false(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac), "tga already has mac entry for {} of ECVA in cache".format(self.apply_vrf_interface[0]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[0]))
        self.step.genStep("Now check that ping to tga2 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0],
                            ping=True, tcp_ports=[], udp_ports=[])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.apply_vrf_interface[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': self.apply_vrf_interface[1]}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[0], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac),
                     "failed to get arp entry for {}".format(self.dst_ip[0]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[0], action="deny")
        self.deleteIntersegment_DNAT(segment=self.src_segment)
        self.step.genStep("Update {} interface in Blue segment".format(self.apply_vrf_interface[1]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[1]],
                                           vrfs=[self.apply_vrf_segments[2]], all_update=False, zone_update=True)
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[1], dst_segment=self.vrfs_1[2], dst_ip=self.proxy_nw[1])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[2], action="allow")
        self.step.genStep("Flush out ARP ARP entry in tga for tga2 IP if any")
        self.flush_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0])

        self.step.genStep("Configure proxy-arp again till VXOA-61995 is fixed")
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=True)
        self.step.genStep("Now check that ping to tga2 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0],
                            ping=True, tcp_ports=[], udp_ports=[])
        self.dst_segment = self.vrfs_1[2]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.apply_vrf_interface[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': self.apply_vrf_interface[1]}]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[0], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac),
                    "failed to get arp entry for {}".format(self.dst_ip[0]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[2], action="deny")
        self.deleteIntersegment_DNAT(segment=self.src_segment)
        self.step.genStep("Update {} interface in Deafult segment".format(self.apply_vrf_interface[1]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[1]],
                                           vrfs=[self.apply_vrf_segments[0]], all_update=False, zone_update=True)
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[1], dst_segment=self.vrfs_1[0], dst_ip=self.proxy_nw[1])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[0], action="allow")
        self.step.genStep("Flush out ARP ARP entry in tga for tga2 IP if any")
        self.flush_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0])
        self.step.genStep("Configure proxy-arp again till VXOA-61995 is fixed")
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=True)
        self.step.genStep("Now check that ping to tga2 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0],
                            ping=True, tcp_ports=[], udp_ports=[])
        self.dst_segment = self.vrfs_1[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface',
             'value': self.apply_vrf_interface[0]},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface',
             'value': self.apply_vrf_interface[1]}]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[0], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac),
                    "failed to get arp entry for {}".format(self.dst_ip[0]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[0]))
            self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], label_name=False, enable=False)
            assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[0], status=False),
                        "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[0]))
            self.step.genStep("Update {} and {} interface IPs and mask".format(self.apply_vrf_interface[0],
                                                                               self.apply_vrf_interface[1]))
            self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[0], self.apply_vrf_interface[1]],
                                               vrfs=[self.apply_vrf_segments[0], self.apply_vrf_segments[0]],
                                               all_update=False, ip_update=True, zone_update=True, ips=[self.orig_ip[1], self.orig_ip[2]],
                                               mask=[self.proxy_mask[2], self.proxy_mask[2]])
            #tg ip revert
            self.del_tg_route(tg=self.traffic_dst1, target_network=self.proxy_nw[0], mask=self.proxy_mask[1], gw=self.proxy_ip[2],
                         dev=self.apply_vrf_interface[7])
            self.step.genStep("Update tga IP and mask")
            self.change_tg_ip_mask(tg=self.traffic_src1, interface=self.apply_vrf_interface[7], orig_ip=self.proxy_ip[0],
                                   new_ip=self.orig_ip[0], orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0],
                                   ip_change=True, mask_change=True)
            self.step.genStep("Update tga2 IP and mask")
            self.change_tg_ip_mask(tg=self.traffic_dst1, interface=self.apply_vrf_interface[7], orig_ip=self.proxy_ip[3],
                                   new_ip=self.orig_ip[3], orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0],
                                   ip_change=True, mask_change=True)
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                       dst_segment=self.vrfs_1[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.src_segment)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)