import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc18_vrf_proxy_arp_with_wan_intf_in_def_segment
]
class TestTc18VrfProxyARPWithWanIntfInDefSegment(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check proxy ARP functionality on wan interface with Default segment using interface name
    1. Check State of proxy ARP - disabled by default
    2. Configure tg IPs and interface IPs like below
       wanem - <redacted-ip>/28
       wan0 - <redacted-ip>/28
       tga4 - <redacted-ip>/28
       wan2 - <redacted-ip>/28
    3. Add tg route in tga4 to reach the network <redacted-ip>/28 via wan2
       route add -net <redacted-ip> netmask 255.255.255.240 gw <redacted-ip> dev eth1
    4. Change the mask of wanem eth1 to /24
    5. ping tga4 eth1 IP, ping should fail
    6. Check arp entry for tga4 eth1 IP, arp should fail
    7. Enable proxy-arp
    8. ping tga4 eth1 IP, ping should succeed
    9. Check arp entry for tga4 eth1 IP, arp entry should show wan0 MAC for tga4 eth1 IP
    Features: VRF, ARP, Proxy-ARP, Security policy
    author: Anil Rao
    """

    def init(self):
        self.traffic_src1 = self.traffic_src[1]
        self.traffic_dst1 = self.traffic_dst[1]
        self.sp1_wan0_mac = self.get_mac_from_interface(sp=self.sp1, interface=self.apply_vrf_interface[3])
        self.zones = ["Default"]
        self.vrfs_1 = ["Default"]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]

    def test_tc18_vrf_proxy_arp_with_wan_intf_in_def_segment(self):
        self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[3]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[3]))

        self.step.genStep("Update {} and {} interface IPs and mask".format(self.apply_vrf_interface[3], self.apply_vrf_interface[8]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[3], self.apply_vrf_interface[8]],
                vrfs=[self.apply_vrf_segments[0], self.apply_vrf_segments[0]],
                all_update=False, ip_update=True, ips=[self.proxy_ip_wan[1], self.proxy_ip_wan[2]],
                mask=[self.proxy_mask[3], self.proxy_mask[3]], nexthop_update=True, next_hops=[self.proxy_ip_wan[0], self.proxy_ip_wan[3]])
        self.step.genStep("Update wanem IP and mask")
        self.change_wanem_ip_mask(wanem_session=self.all_wanem_sess[0], interface=self.apply_vrf_interface[7], orig_ip=self.orig_ip_wan[0], new_ip=self.proxy_ip_wan[0], orig_mask=self.proxy_mask[0], new_mask=self.proxy_mask[1], ip_change=True, mask_change=True)
        self.step.genStep("Update tga4 IP and mask")
        self.change_tg_ip_mask(tg=self.traffic_dst1, interface=self.apply_vrf_interface[7], orig_ip=self.orig_ip_wan[3], new_ip=self.proxy_ip_wan[3], orig_mask=self.proxy_mask[0], new_mask=self.proxy_mask[1], ip_change=True, mask_change=True)
        self.add_tg_route(tg=self.traffic_dst1, target_network=self.proxy_nw[3], mask=self.proxy_mask[1], gw=self.proxy_ip_wan[2], dev=self.apply_vrf_interface[7])
        self.step.genStep("Update wanem mask as {}".format(self.proxy_mask[0]))
        self.change_wanem_ip_mask(wanem_session=self.all_wanem_sess[0], interface=self.apply_vrf_interface[7], orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0], mask_change=True)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_type='wanem', wanem_ip=self.src_ip[2], src_ip=self.src_ip[2], dst_ip=self.dst_ip[2], ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify there are no flows in ECVA")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.src_ip[2], dst_ip=self.dst_ip[2]))

        self.step.genStep("Check that ARP entry is not generated for tga4 IP")
        assert_false(self.validate_arp_entry_wanem(wanem_session=self.all_wanem_sess[0], ip=self.dst_ip[2], mac=self.sp1_wan0_mac), "wanem already has mac entry for {} of ECVA in cache".format(self.apply_vrf_interface[3]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[3]))
        self.step.genStep("Now check that ping to tga4 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_type='wanem', wanem_ip=self.src_ip[2], src_ip=self.src_ip[2], dst_ip=self.dst_ip[2],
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.apply_vrf_interface[3]}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[2], dst_ip=self.dst_ip[2], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga4 IP")
        assert_true(self.validate_arp_entry_wanem(wanem_session=self.all_wanem_sess[0], ip=self.dst_ip[2], mac=self.sp1_wan0_mac),
                     "failed to get arp entry for {}".format(self.dst_ip[2]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[3]))
            self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], label_name=False, enable=False)
            assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[3], status=False),
                        "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[3]))
            self.step.genStep("Update {} and {} interface IPs and mask".format(self.apply_vrf_interface[3],
                                                                               self.apply_vrf_interface[8]))
            self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[3], self.apply_vrf_interface[8]],
                vrfs=[self.apply_vrf_segments[0], self.apply_vrf_segments[0]],
                all_update=False, ip_update=True, ips=[self.orig_ip_wan[1], self.orig_ip_wan[2]],
                mask=[self.proxy_mask[2], self.proxy_mask[2]], nexthop_update=True, next_hops=[self.proxy_ip_wan[0], self.orig_ip_wan[3]])
            #tg ip revert
            self.del_tg_route(tg=self.traffic_dst1, target_network=self.proxy_nw[3], mask=self.proxy_mask[1], gw=self.proxy_ip_wan[2],
                         dev=self.apply_vrf_interface[7])
            self.step.genStep("Update wanem IP and mask")
            self.change_wanem_ip_mask(wanem_session=self.all_wanem_sess[0], interface=self.apply_vrf_interface[7],
                                      orig_ip=self.proxy_ip_wan[0], new_ip=self.orig_ip_wan[0],
                                      orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0], ip_change=True,
                                      mask_change=True)
            self.step.genStep("Update tga4 IP and mask")
            self.change_tg_ip_mask(tg=self.traffic_dst1, interface=self.apply_vrf_interface[7], orig_ip=self.proxy_ip_wan[3],
                                   new_ip=self.orig_ip_wan[3], orig_mask=self.proxy_mask[1], new_mask=self.proxy_mask[0],
                                   ip_change=True, mask_change=True)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)