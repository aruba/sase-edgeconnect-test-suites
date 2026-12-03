import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp,
    pytest.mark.test_tc17_vrf_proxy_arp_with_vlan_recv_intf_in_red_and_def_segment
]
class TestTc17VrfProxyARPWithVlanRecvIntfInRedAndDefSegment(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check proxy ARP functionality on vlan interface with Red and Default segment using interface name
    1. Configure tg IPs and interface IPs like below
       tga eth1.100 - <redacted-ip>/28
       lan0.100 - <redacted-ip>/28
       tga2 eth1.100 - <redacted-ip>/28
       lan1.100 - <redacted-ip>/28
    2. Add tg route in tga2 to reach the network <redacted-ip>/28 via lan1.100
       route add -net <redacted-ip> netmask 255.255.255.240 gw <redacted-ip> dev eth1.100
    3. Check the state of proxy ARP on lan0.100 - disabled by default
    4. Change the mask of tga to /24
    5. ping tga2 eth1.100 IP, ping should fail
    6. Check arp entry for tga2 eth1.100 IP, arp should fail
    7. Enable proxy-arp
    8. ping tga2 eth1.100 IP, ping should succeed
    9. Check arp entry for tga2 eth1.100 IP, arp entry should show lan0 MAC for tga2 eth1.100 IP
    10. Now change the lan0.100 interface from Red segment to Default segment and repeat ping and ARP test
    11. Now change the lan1.100 interface from Default segment to Red segment and repeat ping and ARP test
    Features: VRF, ARP, Proxy-ARP, Security policy, VLAN, sub-interface
    author: Anil Rao
    """

    def init(self):
        self.traffic_src1 = self.traffic_src[0]
        self.traffic_dst1 = self.traffic_dst[0]
        self.target_ip = self.drive_data['flow_dst_ip'][1]
        self.sp1_lan0_mac = self.get_mac_from_interface(sp=self.sp1, interface=self.apply_vrf_interface[0])
        self.zones = ["Default"]
        self.vrfs_1 = ["Default", "red"]
        self.src_segment = self.vrfs_1[1]
        self.dst_segment = self.vrfs_1[0]
        self.vlan_100 = "100"
        self.lan0_sub_int_ip1 = self.drive_data["sub_int_proxy_ip"][1]
        self.lan1_sub_int_ip1 = self.drive_data["sub_int_proxy_ip"][2]
        self.tga_eth1_100_ip = self.drive_data["sub_int_proxy_ip"][0]
        self.tga2_eth1_100_ip = self.drive_data["sub_int_proxy_ip"][3]
        self.tga_eth1_intf_name = self.drive_data["apply_vrf_interface"][7]
        self.lan0_sub_int_nw = self.drive_data["sub_interface_nw"][0]
        self.tga_eth1_ip_mask = self.proxy_mask[3]
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_1[1],
                "zone": self.zones[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_sub_int_ip1,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>/28
                "vlan": self.vlan_100
            }]
        self.update_dep_lan1_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan1_sub_int_ip1,  # ECVA lan0.100 sub ifcae ip - <redacted-ip>/28
                "vlan": self.vlan_100
            }]

    def test_tc17_vrf_proxy_arp_with_vlan_recv_intf_in_red_and_def_segment(self):
        self.step.genStep("Update {} and {} interface of ECVA with def segment and def zone".format(self.apply_vrf_interface[0], self.apply_vrf_interface[1]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[0], self.apply_vrf_interface[1]],
                                           vrfs=[self.apply_vrf_segments[0], self.apply_vrf_segments[0]],
                                           only_vrf_update=True, zones=[self.zones[0], self.zones[0]])
        self.step.genStep("Update deployment profile of ECVA with lan0.100 interface in Def segment and Def zone")
        self.add_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0], mask=self.proxy_mask[3], zone_update=True)
        self.step.genStep("Update deployment profile of ECVA with lan1.100 interface in Def segment and Def zone")
        self.add_sub_interface(self.sp1, self.apply_vrf_interface[1], self.lan1_sub_int_ip1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan1_100[0], mask=self.proxy_mask[3], zone_update=True)

        self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))

        self.step.genStep("Create tga eth1.100 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tga_eth1_100_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("ifconfig {0}.{1} up".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan0_sub_int_nw,
                                                                   self.tga_eth1_ip_mask, self.lan0_sub_int_ip1,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Create tga2 eth1.100 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tga2_eth1_100_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("ifconfig {0}.{1} up".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan0_sub_int_nw,
                                                                   self.tga_eth1_ip_mask, self.lan1_sub_int_ip1,
                                                                   self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Update tga mask as {}".format(self.proxy_mask[0]))
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute(
                "ifconfig {0}.{3} {1}/{2}".format(self.tga_eth1_intf_name, self.tga_eth1_100_ip,
                                                            self.proxy_mask[2], self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.addIntersegment_DNAT(src_segment=self.vrfs_1[1], dst_segment=self.vrfs_1[0], dst_ip=self.proxy_nw[2])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[0], action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[1], dst_ip=self.dst_ip[1], ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify there are no flows in ECVA")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.src_ip[1], dst_ip=self.dst_ip[1]))

        self.step.genStep("Check that ARP entry is not generated for tga2 eth1.100 IP")
        assert_false(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1], mac=self.sp1_lan0_mac), "tga already has mac entry for {} of ECVA in cache".format(self.apply_vrf_interface[0]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[5]))
        self.step.genStep("Now check that ping to tga2 eth1.100 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[1], dst_ip=self.dst_ip[1],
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[1], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 eth1.100 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1], mac=self.sp1_lan0_mac),
                     "failed to get arp entry for {}".format(self.dst_ip[1]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[1],
                                   dst_segment=self.vrfs_1[0], action="deny")
        self.deleteIntersegment_DNAT(segment=self.src_segment)
        self.step.genStep("Update deployment profile of ECVA with lan0.100 in Def segment and Def zone")
        self.update_dep_lan0_100 = [
            {"phy_interface": self.apply_vrf_interface[0],
             "vrf": self.vrfs_1[0],
             "zone": self.zones[0],
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.apply_vrf_interface[0]],
                                           vrfs=[self.vrfs_1[0]], zones=[self.zones[0]],
                                           sub_int_update=True, sub_interfaces=self.update_dep_lan0_100)
        self.step.genStep("Flush out ARP ARP entry in tga for tga2 IP if any")
        self.flush_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1])
        self.step.genStep("Configure proxy-arp again till VXOA-61995 is fixed")
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        self.step.genStep("Now check that ping to tga2 eth1.100 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[1], dst_ip=self.dst_ip[1],
                            ping=True, tcp_ports=[], udp_ports=[])
        self.src_segment = self.vrfs_1[0]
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[1], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 eth1.100 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1], mac=self.sp1_lan0_mac),
                    "failed to get arp entry for {}".format(self.dst_ip[1]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.step.genStep("Update deployment profile of ECVA with lan1.100 in Red segment and Def zone")
        self.update_dep_lan1_100 = [
            {"phy_interface": self.apply_vrf_interface[1],
             "vrf": self.vrfs_1[1],
             "zone": self.zones[0],
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=[self.apply_vrf_interface[1]],
                                           vrfs=[self.vrfs_1[0]], zones=[self.zones[0]],
                                           sub_int_update=True, sub_interfaces=self.update_dep_lan1_100)
        self.addIntersegment_DNAT(src_segment=self.vrfs_1[0], dst_segment=self.vrfs_1[1], dst_ip=self.proxy_nw[2])
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                   dst_segment=self.vrfs_1[1], action="allow")
        self.step.genStep("Flush out ARP ARP entry in tga for tga2 IP if any")
        self.flush_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1])
        self.step.genStep("Configure proxy-arp again till VXOA-61995 is fixed")
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        self.step.genStep("Now check that ping to tga2 eth1.100 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[1], dst_ip=self.dst_ip[1],
                            ping=True, tcp_ports=[], udp_ports=[])
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[1]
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[1], dst_ip=self.dst_ip[1], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tga2 eth1.100 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[1], mac=self.sp1_lan0_mac),
                    "failed to get arp entry for {}".format(self.dst_ip[1]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
            self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
            assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                        "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))
            self.step.genStep("Delete lan0.100 and lan1.100 sub interfaces on ECVA")
            self.del_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_100)
            self.del_sub_interface(self.sp1, self.apply_vrf_interface[1], self.lan1_sub_int_ip1, vlan=self.vlan_100)
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_1[0],
                                       dst_segment=self.vrfs_1[1], action="deny")
            self.deleteIntersegment_DNAT(segment=self.src_segment)
            #tg ip revert
            self.step.genStep("Delete sub-interfaces in tga")
            try:
                tgs = createSpecificTgInfos([self.traffic_src1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_100))
                self.traffic_src_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_src_sess.close()

            self.step.genStep("Delete sub-interfaces in tga2")
            try:
                tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tga_eth1_intf_name, self.vlan_100))
                self.traffic_src_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_src_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)