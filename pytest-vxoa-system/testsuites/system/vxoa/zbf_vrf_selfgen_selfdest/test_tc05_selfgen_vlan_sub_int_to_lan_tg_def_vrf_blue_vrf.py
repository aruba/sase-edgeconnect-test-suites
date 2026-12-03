import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp

pytestmark = [
    pytest.mark.test_vrf_zbf_selfgen_selfdest,
    pytest.mark.test_tc05_selfgen_vlan_sub_int_to_lan_tg_def_vrf_blue_vrf
]
class TestTc05SelfgenVlanSubIntToLanTgDefVrfBlueVrf(SystemVrfZoneDatapathTemp, TestCase):
    """
    VXOA-58433: Testcase for Selfgen traffic from Sub interface to lan side TG
                1. with Default segment and Blue zone on lan side
                2. with Blue segment and Blue zone on lan side
            Features: VRF, ZBF, Selfgen, Selfdest, Firewall, Security policy
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1] #lan0
        self.zones = [self.blue_zone, "Default"]
        self.vrfs_sp1 = [self.blue_segment, "Default"]
        self.src_segment = self.vrfs_sp1[1]
        self.dst_segment = self.vrfs_sp1[1]
        self.vlan_100 = "100"
        self.lan0_sub_int_ip1 = self.lan0_sub_int_ip3
        self.tga_eth1_100_ip = self.lan0_sub_int_ip4
        self.tga_eth1_intf_name = self.drive_data["apply_vrf_interface"][3]
        self.lan0_sub_int_nw = self.drive_data["lan0_sub_int_nw"][0]
        self.tga_eth1_ip_mask = "24"
        self.update_dep_lan0_100 = [
            {
                "vrf": self.vrfs_sp1[1],
                "zone": self.zones[0],
                "label": self.all_lan_labels[1],
                "ip": self.lan0_sub_int_ip1,  #ECVA lan0.100 sub ifcae ip - <redacted-ip>/24
                "vlan": self.vlan_100
            }]

    def test_tc05_selfgen_vlan_sub_int_to_lan_tg_def_vrf_blue_vrf(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in Default segment and Default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=[self.vrfs_sp1[1]], zones=[self.zones[1]])
        self.step.genStep(
            "Update deployment profile of ECVA with lan0.100 interface in Default segment and Blue zone")
        self.add_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1, vlan=self.vlan_100,
                               update_dep=self.update_dep_lan0_100[0])

        self.step.genStep("Create tga eth1.100 IP address")
        try:
            tgs = createSpecificTgInfos([self.traffic_src1], 'full')
            self.traffic_sess = tgs[0]['tgsess']
            self.traffic_sess.execute("vconfig add {} {}".format(self.tga_eth1_intf_name, self.vlan_100))
            self.traffic_sess.execute(
                "ip address add {1}/{2} dev {0}.{3}".format(self.tga_eth1_intf_name, self.tga_eth1_100_ip,
                                                            self.tga_eth1_ip_mask, self.vlan_100))
            self.traffic_sess.execute("service network restart")
            self.step.genInfo("Waiting for command to get completed")
            time.sleep(30)
            self.traffic_sess.execute(
                "route add -net {1}/{2} gw {3} dev {0}.{4}".format(self.tga_eth1_intf_name, self.lan0_sub_int_nw,
                                                self.tga_eth1_ip_mask, self.lan0_sub_int_ip1, self.vlan_100))
        except Exception as e:
            self.step.genStep("Exception: {}".format(e))
        finally:
            self.traffic_sess.close()

        self.step.genStep("Ping to tga eth1.100")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_src1, src_ip=self.lan0_sub_int_ip1, ping=False, ping_sp=True,
                            src_type='sp', translated_dst_ip=self.tga_eth1_100_ip)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_segment_flow_details = [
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
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }]

        assert_true(self.verifyFlowDetail(src_ip=self.lan0_sub_int_ip1, dst_ip=self.tga_eth1_100_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details))
        self.abortSpTraffic(src=self.sp1, only_source=True)
        self.resetFlows()

        self.step.genStep(
            "Update deployment profile of ECVA with lan0.100 interface in Blue segment and Blue zone")
        self.update_dep_lan0_100 = [
            {"phy_interface": self.interfaces_sp1[0],
             "vrf": self.vrfs_sp1[0],
             "zone": self.zones[0],
             }]
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1, vrfs=[self.vrfs_sp1[1]], zones=[self.zones[1]],
                               sub_int_update=True, sub_interfaces=self.update_dep_lan0_100)

        self.step.genStep("Ping to tga eth1.100 with -seg option as blue")
        self.sendallTraffic(src=self.sp1, dst=self.traffic_dst4, src_ip=self.lan0_sub_int_ip1, ping=False, ping_sp=True,
                            src_type='sp', translated_dst_ip=self.tga_eth1_100_ip, seg=self.vrfs_sp1[0], use_only_seg=True)

        self.src_segment = self.vrfs_sp1[0]
        self.dst_segment = self.vrfs_sp1[0]
        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        expected_segment_flow_details = [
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
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Implicit Policy'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }]

        assert_true(
            self.verifyFlowDetail(src_ip=self.lan0_sub_int_ip1, dst_ip=self.tga_eth1_100_ip, sp=self.sp1, port=0,
                                  multiple_details=True, expected_flow_details=expected_segment_flow_details))

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortSpTraffic(src=self.sp1, only_source=True)
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.del_sub_interface(self.sp1, self.interfaces_sp1[0], self.lan0_sub_int_ip1, vlan=self.vlan_100)
            self.step.genStep("Remove routes and eth1.100 interface from tga")
            try:
                tgs = createSpecificTgInfos([self.traffic_src1], 'full')
                self.traffic_src_sess = tgs[0]['tgsess']
                self.traffic_src_sess.execute("route del -net {}/{}".format(self.lan0_sub_int_nw, self.tga_eth1_ip_mask))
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