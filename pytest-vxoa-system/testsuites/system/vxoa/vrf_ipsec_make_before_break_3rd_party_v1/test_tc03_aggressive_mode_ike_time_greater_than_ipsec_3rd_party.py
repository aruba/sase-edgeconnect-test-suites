import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from templates.vxoa.system_vxoa_vrf_ipsec_mbb_temp import SystemVxoaVrfIpsecMbbTemp

pytestmark = [
    pytest.mark.test_vrf_ipsec_make_before_break_3rd_party,
    pytest.mark.test_tc03_aggressive_mode_ike_time_greater_than_ipsec_3rd_party
]
class TestTc03AggressiveModeIkeTimeGreaterThanIpsec3rdParty(SystemVxoaVrfIpsecMbbTemp, TestCase):
    """
    VXOA-60266: Testcase to verify 3rd party IPSec tunnel with aggressive mode IKE and IPSec configuration without any traffic loss
            when IKE rekey time greater than IPSec
    Features: IPsec, IKEv1, IKEv2, Keyrotation, 3rd_party, Cisco_ipsec, VTI, crypto, Static_Routing, VRF
    author: Anil Rao
    """

    def init(self):
        self.zones = ["Default"]
        self.vrfs_def = ["Default"]
        self.src_segment = self.vrfs_def[0]
        self.dst_segment = self.vrfs_def[0]
        self.tcp_ports = [self.ports[1]]
        self.icmp_port = self.ports[0]
        self.tolerance = 10

    def test_tc03_aggressive_mode_ike_time_greater_than_ipsec_3rd_party(self):

        self.step.genStep("Edit Tunnel Settings")
        self.edit_3rd_party_tunnel_settings(sp=self.sp1, tunnel_name=self.ipsec_ecva, ike_version=1, ike_rekey_timer=35,
        ipsec_rekey_timer=30, pfs_enable=False, exchange_mode=self.exchangeMode[1], ipsec_rekey_lifebytes=0, pfs_group="14")
        time.sleep(15)
        self.step.genStep("######### Verifing IPSEC Tunnel {} #########".format(self.ipsec_ecva))
        self.verifyIpsecTunnelUp(self.spsessions[0], tunnel=self.ipsec_ecva)

        self.sendallTraffic(src=self.traffic_src3, dst=self.traffic_dst3, ping=True, tcp_ports=self.tcp_ports, udp_ports=[], tcp_traffic_duration=9000)

        self.step.genStep("Verify MBB")
        self.verify_3rd_party_ike_rekey(src=self.sp1, tunnel_name=self.ipsec_ecva, ike_rekey_timer=35)
        self.verify_3rd_party_ipsec_rekey(src=self.sp1, tunnel_name=self.ipsec_ecva, ipsec_retry_count=30)

        src_seg_id = self.get_segment_id(segment=self.src_segment)
        dst_seg_id = self.get_segment_id(segment=self.dst_segment)
        src_seg = self.src_segment + " (" + str(src_seg_id) + ")"
        dst_seg = self.dst_segment + " (" + str(dst_seg_id) + ")"
        src_zone_id = self.get_zone_id_vrf(segment_name=self.src_segment, zone_name=self.zones[0])
        dst_zone_id = self.get_zone_id_vrf(segment_name=self.dst_segment, zone_name=self.zones[0])
        src_zone = self.zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.zones[0] + " (" + str(dst_zone_id) + ")"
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
                 'value': 'None'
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

            expected_flow_details_sp2 = [
                {'section': 'General',
                 'sub_section': 'Security',
                 'flow_field': 'Reason',
                 'value': 'Allowed by peer'
                 }]
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, sp=self.sp1, port=port,
                                      multiple_details=True, expected_flow_details=expected_flow_details_sp1))
            assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, sp=self.sp2, port=port,
                                      multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.validate_ping_traffic(packet_count_check=True, tolerance=8)
        try:
            self.abortTraffic()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        time.sleep(20)
        ecva_stats = self.get_flow_details(sp=self.sp1, port=self.tcp_ports[0], src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, end_time="5m", protocol="tcp")
        self.step.genInfo("ecva_stats: {}".format(ecva_stats['Performance']['Application Performance']['Server Packet Count']))
        ecvb_stats = self.get_flow_details(sp=self.sp2, port=self.tcp_ports[0], src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, end_time="5m", protocol="tcp")
        self.step.genInfo("ecvb_stats: {}".format(ecvb_stats['Performance']['Application Performance']['Server Packet Count']))
        diff_stats = abs(int(ecva_stats['Performance']['Application Performance']['Server Packet Count']) - int(ecvb_stats['Performance']['Application Performance']['Server Packet Count']))
        if int(ecva_stats['Performance']['Application Performance']['Server Packet Count']) != 0:
            self.tolerance = diff_stats * 1000 / int(ecva_stats['Performance']['Application Performance']['Server Packet Count'])
        assert self.tolerance <= 1, "drops seen with tcp traffic {}".format(self.tolerance)

    def tearDown(self):
        try:
            self.step.genInfo("Restore settings as part of Tear down process.")
            self.abortTraffic()
            self.resetFlows()
            for src_sess in self.all_src_sess:
                src_sess.close()
            for dst_sess in self.all_dst_sess:
                dst_sess.close()
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)