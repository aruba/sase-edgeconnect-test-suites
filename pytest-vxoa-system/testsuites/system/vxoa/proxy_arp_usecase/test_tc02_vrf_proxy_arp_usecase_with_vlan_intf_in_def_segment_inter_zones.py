import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_proxy_arp_temp import SystemVxoaVrfProxyARPTemp

pytestmark = [
    pytest.mark.test_vrf_proxy_arp_usecase,
    pytest.mark.test_tc02_vrf_proxy_arp_usecase_with_vlan_intf_in_def_segment_inter_zones
]
class TestTc02VrfProxyARPUsecaseWithVlanIntfInDefSegmentInterZones(SystemVxoaVrfProxyARPTemp, TestCase):
    """
    VXOA-: Check proxy ARP functionality on vlan interface with Default segment using interface name with Aruba switch in between
     with inter zones to check ZBF behavior
    1. Check State of proxy ARP - disabled by default
    2. Configure HA between ECVA and ECVB
    3. Configure BIO with hub and spoke topology
    4. Configure tg2 and tg4 eth1.113 interface with IPs <redacted-ip>, <redacted-ip> respectively
    5. Configure security policy and DNAT rules
    6. ping tg4 IP, ping should fail
    7. Check arp entry for tg4 IP, arp should fail
    8. Enable proxy-arp on lan0.113 on ECVA
    9. ping tg4 IP, ping should succeed
    10. Check arp entry for tg4 IP, arp entry should show lan0 MAC for tg4 IP
    Features: VRF, ARP, Proxy-ARP, Security policy, Hub and Spoke, ZBF
    author: Anil Rao
    """

    def init(self):
        self.traffic_src1 = self.traffic_src[0]
        self.traffic_dst1 = self.traffic_dst[0]
        self.target_ip = self.drive_data['flow_dst_ip'][0]
        self.sp1_lan0_mac = self.get_mac_from_interface(sp=self.sp1, interface=self.apply_vrf_interface[0])
        self.zones = ["Default", "red"]
        self.vrfs_1 = ["Default"]
        self.src_segment = self.vrfs_1[0]
        self.dst_segment = self.vrfs_1[0]
        self.vlan_113 = "113"
        self.vlan_213 = "213"
        self.lan0_sub_int_ip1 = self.drive_data["sub_interface_ip"][1]
        self.lan1_sub_int_ip1 = self.drive_data["sub_interface_ip"][3]
        self.tg2_eth1_113_ip = self.drive_data["sub_int_proxy_ip"][0]
        self.tg4_eth1_113_ip = self.drive_data["sub_int_proxy_ip"][2]
        self.tg2_eth1_intf_name = self.drive_data["apply_vrf_interface"][7]
        self.lan0_sub_int_nw = self.drive_data["sub_interface_nw"][0]
        self.tg_eth1_ip_mask = self.proxy_mask[2]
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[1],
                "label": self.all_lan_labels[0],
                "ip": self.lan0_sub_int_ip1,  # ECVA lan0.213
                "vlan": self.vlan_213
            }]
        self.update_dep_lan1_100 = [
            {
                "vrf": self.vrfs_1[0],
                "zone": self.zones[0],
                "label": self.all_lan_labels[0],
                "ip": self.lan1_sub_int_ip1,  # ECVB lan0.213
                "vlan": self.vlan_213
            }]

    def test_tc02_vrf_proxy_arp_usecase_with_vlan_intf_in_def_segment_inter_zones(self):
        self.step.genStep("Update {} interface of ECVA with def segment and def zone".format(self.apply_vrf_interface[0]))
        self.update_deployment_profile_vrf(self.sp1, interfaces=[self.apply_vrf_interface[0]],
                                 vrfs=[self.apply_vrf_segments[0]], only_vrf_update=True, zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVA with lan0.213 interface in Def segment and Def zone")
        self.add_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_213,
                               update_dep=self.update_dep_lan0_100[0], mask=self.proxy_mask[2])
        self.step.genStep("Update {} interface of ECVB with def segment and def zone".format(self.apply_vrf_interface[0]))
        self.update_deployment_profile_vrf(self.sp2, interfaces=[self.apply_vrf_interface[0]],
                                    vrfs=[self.apply_vrf_segments[0]], only_vrf_update=True, zones=[self.zones[0]])
        self.step.genStep("Update deployment profile of ECVB with lan0.213 interface in Def segment and Def zone")
        self.add_sub_interface(self.sp2, self.apply_vrf_interface[0], self.lan1_sub_int_ip1, vlan=self.vlan_213,
                               update_dep=self.update_dep_lan1_100[0], mask=self.proxy_mask[2])

        self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                    "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))

        self.step.genStep("Create tga eth1.113 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tg2_eth1_intf_name, self.vlan_113))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tg2_eth1_intf_name, self.tg2_eth1_113_ip,
                                                            self.tg_eth1_ip_mask, self.vlan_113))
            self.traffic_sess.execute("ifconfig {0}.{1} up".format(self.tg2_eth1_intf_name, self.vlan_113))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            # self.traffic_sess.execute(
            #     "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tg2_eth1_intf_name, self.lan0_sub_int_nw,
            #                                                        self.tg_eth1_ip_mask, self.lan0_sub_int_ip1,
            #                                                        self.vlan_113))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Create tga2 eth1.113 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tg2_eth1_intf_name, self.vlan_113))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tg2_eth1_intf_name, self.tg4_eth1_113_ip,
                                                            self.tg_eth1_ip_mask, self.vlan_113))
            self.traffic_sess.execute("ifconfig {0}.{1} up".format(self.tg2_eth1_intf_name, self.vlan_113))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            # self.traffic_sess.execute(
            #     "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tg2_eth1_intf_name, self.lan0_sub_int_nw,
            #                                                        self.tg_eth1_ip_mask, self.lan1_sub_int_ip1,
            #                                                        self.vlan_113))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0],
                            ping=True, tcp_ports=[], udp_ports=[])
        self.step.genStep("Verify there are no flows in ECVA")
        assert_true(self.verifyFlowsCount(0, ports=['0'], protocol="icmp", sp=self.sp1, src_ip=self.src_ip[0],
                                          dst_ip=self.dst_ip[0]))

        self.step.genStep("Check that ARP entry is not generated for tg4 eth1.113 IP")
        assert_false(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac),
                     "tga already has mac entry for {} of ECVA in cache".format(self.apply_vrf_interface[0]))
        self.abortTraffic(only_source=True)
        self.resetFlows()

        self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=True)
        assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=True),
                    "Proxy-arp is not enabled on {}".format(self.apply_vrf_interface[5]))
        self.step.genStep("Now check that ping to tg4 eth1.113 IP succeeds")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.src_ip[0], dst_ip=self.dst_ip[0],
                            ping=True, tcp_ports=[], udp_ports=[])

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[1])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[1])
        src_zone = self.zones[1] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[1] + " (" + str(dst_zone_id) + ")"
        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': src_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': dst_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone}
        ]

        assert_true(self.verifyFlowDetail(src_ip=self.src_ip[0], dst_ip=self.dst_ip[0], sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))

        self.step.genStep("Check that ARP entry is generated for tg4 eth1.113 IP")
        assert_true(self.validate_arp_entry(tg=self.traffic_src1, ip=self.dst_ip[0], mac=self.sp1_lan0_mac),
                    "failed to get arp entry for {}".format(self.dst_ip[0]))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic(only_source=True)
            self.resetFlows()
            self.step.genStep("Disable Proxy ARP on {}".format(self.apply_vrf_interface[5]))
            self.configure_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], label_name=False, enable=False)
            assert_true(self.verify_proxy_arp(sp=self.sp1, interface=self.apply_vrf_interface[5], status=False),
                        "Proxy-arp is not disabled on {}".format(self.apply_vrf_interface[5]))
            self.step.genStep("Delete lan0.213 and lan0.213 sub interfaces on ECVA and ECVB")
            self.del_sub_interface(self.sp1, self.apply_vrf_interface[0], self.lan0_sub_int_ip1, vlan=self.vlan_213)
            self.del_sub_interface(self.sp2, self.apply_vrf_interface[0], self.lan1_sub_int_ip1, vlan=self.vlan_213)
            # tg ip revert
            self.step.genStep("Delete sub-interfaces in tg2")
            try:
                tgs = createSpecificTgInfos([self.traffic_src1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tg2_eth1_intf_name, self.vlan_113))
                self.traffic_src_sess.execute("service network restart")
                self.step.genInfo("Waiting for command to get completed")
                time.sleep(30)
            except Exception as e:
                self.step.genStep("Exception: {}".format(e))
            finally:
                self.traffic_src_sess.close()

            self.step.genStep("Delete sub-interfaces in tg4")
            try:
                tgs = createSpecificTgInfos([self.traffic_dst1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_src_sess.execute("vconfig rem {}.{}".format(self.tg2_eth1_intf_name, self.vlan_113))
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