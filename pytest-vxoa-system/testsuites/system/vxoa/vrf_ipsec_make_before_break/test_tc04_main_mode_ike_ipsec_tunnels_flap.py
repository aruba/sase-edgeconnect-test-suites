import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break,
    pytest.mark.test_tc04_main_mode_ike_ipsec_tunnels_flap
]
class TestTc04MainModeIkeIpsecTunnelsFlap(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60252: Testcase to verify IPSec tunnel with main mode IKE and IPSec configuration, with ike timer less than ipsec,
     without any traffic loss, after tunnel flap
    Features IPsec, IKEv1, IKEv2, Keyrotation, SP-SP, VRF
    author: Anil Rao
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.interfaces_sp2 = [self.apply_vrf_interface1]  #lan0
        self.zones = ["Default"]
        self.vrfs_def = ["Default"]
        self.vrfs_red = [self.red_segment]
        self.src_segment = self.vrfs_red[0]
        self.dst_segment = self.vrfs_def[0]
        self.ipsec_mode = self.drive_data["encryption"][0]
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])
        self.tcp_ports = [self.ports[1]]
        self.icmp_port = self.ports[0]
        self.tolerance = 10

    def test_tc04_main_mode_ike_ipsec_tunnels_flap(self):
        self.step.genStep("Update deployment profile of ECVA with lan0 interface in red segment, default zone")
        self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                           vrfs=self.vrfs_red, zones=self.zones)
        self.step.genStep("Update deployment profile of ECVB with lan0 interface in default segment, default zone")
        self.update_deployment_profile_vrf(self.sp2, only_vrf_update=True, interfaces=self.interfaces_sp2,
                                           vrfs=self.vrfs_def, zones=self.zones)

        self.step.genStep("Get tunnel alias on which IPSec needs to be configured")
        self.hostname_spa = applianceGetBySp(RestURL.HOSTNAME, self.sp1)
        self.hostname_spb = applianceGetBySp(RestURL.HOSTNAME, self.sp2)
        self.label_MPLS1 = self.drive_data["all_wan_labels"][0]
        self.tunnel_alias_spa = "to_" + self.hostname_spb['hostname'] + "_" + self.label_MPLS1 + "-" + self.label_MPLS1
        self.tunnel_alias_spb = "to_" + self.hostname_spa['hostname'] + "_" + self.label_MPLS1 + "-" + self.label_MPLS1

#        self.tunnel_down(sp=self.sp1, tunnel_name=self.tunnel_alias_spa)
        self.step.genStep("Edit Tunnel Settings with exchange mode as Main")
        self.edit_tunnel_settings(wan_labelid=self.MPLS1[0], mode=self.ipsec_mode, ike_rekey_timer=18, ipsec_rekey_timer=30, pfs_enable=False, exchangeMode=self.exchangeMode[0])
#        self.tunnel_up(sp=self.sp1, tunnel_name=self.tunnel_alias_spa, ike_rekey_timer=18, ipsec_rekey_timer=30)

        self.step.genStep("Bring the tunnel {} down and up".format(self.tunnel_alias_spa))
        self.flap_tunnel(self.sp1, tunnel_name=self.tunnel_alias_spa)
        self.step.genStep("Verify Tunnel Settings for tunnels {} and {}".format(self.tunnel_alias_spa, self.tunnel_alias_spb))
        self.verify_tunnel_settings(tunnels_alias=[self.tunnel_alias_spa, self.tunnel_alias_spb], oper_status="Up - ", admin_status="up", mode=self.ipsec_mode)

        self.addIntersegment_DNAT(src_segment=self.vrfs_red[0], dst_segment=self.vrfs_def[0], dst_ip=self.dnat_dest_ip1)
        self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_red[0],
                                   dst_segment=self.vrfs_def[0], action="allow")
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, ping=True, tcp_ports=self.tcp_ports, udp_ports=[], tcp_traffic_duration=3000)

        self.step.genStep("Verify MBB")
        self.verify_mbb_ike(src=self.sp1, tunnel_name=self.tunnel_alias_spa, ike_rekey_timer=18, ipsec_rekey_timer=30)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
        map_name = self.zones[0] + " to " + self.zones[0] + " (" + str(src_zone_id) + "_" + str(dst_zone_id) + ")"
        proto_map = {"icmp": self.icmp_port, "tcp": self.tcp_ports[0]}
        for proto, port in list(proto_map.items()):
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
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'DNAT Rule ID',
             'value': self.dnat_rule_id[0]
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Protocol',
             'value': proto
            },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': 'Allow'
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Policy'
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
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Map Name',
             'value': map_name
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Priority in Map',
             'value': self.dnat_rule_id[0]
             }]

            expected_flow_details_sp2 = [
            {'section': 'General',
             'sub_section': 'Segments',
             'flow_field': 'NATed Source IP',
             'value': self.snat_ip[0]
            },
            {'section': 'NAT',
             'sub_section': 'LAN SNAT',
             'flow_field': 'NAT IP',
             'value': self.snat_ip[0]
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': 'Allowed by peer'
             }]
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=port,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp2, port=port,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.validate_ping_traffic(packet_count_check=True, tolerance=2)
        try:
            self.abortTraffic()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        time.sleep(20)
        ecva_stats = self.get_flow_details(sp=self.sp1, port=self.tcp_ports[0], src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, end_time="5m", protocol="tcp")
        self.step.genInfo("ecva_stats: {}".format(ecva_stats['Performance']['Application Performance']['Server Packet Count']))
        ecvb_stats = self.get_flow_details(sp=self.sp2, port=self.tcp_ports[0], src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, end_time="5m", protocol="tcp")
        self.step.genInfo(
            "ecvb_stats: {}".format(ecvb_stats['Performance']['Application Performance']['Server Packet Count']))
        diff_stats = abs(int(ecva_stats['Performance']['Application Performance']['Server Packet Count']) - int(
            ecvb_stats['Performance']['Application Performance']['Server Packet Count']))
        if int(ecva_stats['Performance']['Application Performance']['Server Packet Count']) != 0:
            self.tolerance = diff_stats * 1000 / int(ecva_stats['Performance']['Application Performance']['Server Packet Count'])
        assert self.tolerance <= 1, "drops seen with tcp traffic {}".format(self.tolerance)
        #        assert ecva_stats['App Perf']['Application Performance']['Server Packet Count'] == ecvb_stats['App Perf']['Application Performance']['Server Packet Count'], "drops seen with tcp traffic"

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            self.addSecurityPolicy_vrf(src_zone=self.zones[0], dst_zone=self.zones[0], src_segment=self.vrfs_red[0],
                                       dst_segment=self.vrfs_def[0], action="deny")
            self.deleteIntersegment_DNAT(segment=self.src_segment)
            self.step.genStep("Update deployment profile of ECVA with lan0 interface in default segment, default zone")
            self.update_deployment_profile_vrf(self.sp1, only_vrf_update=True, interfaces=self.interfaces_sp1,
                                               vrfs=self.vrfs_def, zones=self.zones)
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)