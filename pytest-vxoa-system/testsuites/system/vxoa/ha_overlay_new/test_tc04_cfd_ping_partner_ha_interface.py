import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers
from templates.vxoa.system_ha_vxoa_overlay_new_temp import SystemHAVXOAOverlayNewTemp


pytestmark = [
    pytest.mark.systemtest_vxoa_ha,
    pytest.mark.ha_overlay_tunnel_common_vrf,
    pytest.mark.test_tc04_cfd_ping_partner_ha_interface
]
class TestCfdPingPartnerHaInterface(SystemHAVXOAOverlayNewTemp):
    """
    VXOA-63559: Testcase to ping partner HA interface in edgeha
    TE-977 - VXOA-62304 - ping failing for partner ha interface in edgeha
    author: mchavda
    Feature: CFD edge ha with vrf
    """
    def init(self):
        self.bonding_policy = 1
        self.interfaces = [self.apply_vrf_interface2]
        self.vrfs = ["Default"]
        self.zones = ["Default"]
        self.ha_src_int_ecva = self.drive_data["HA_interface_ips"][1]
        self.ha_dst_int_ecvb = self.drive_data["HA_interface_ips"][0]
        self.ha_src_int_ecvb = self.drive_data["HA_interface_ips"][3]
        self.ha_dst_int_ecva = self.drive_data["HA_interface_ips"][2]
        self.ha_sub_int_101 = self.drive_data["HA_lan_sub_int"][0]
        self.ha_sub_int_102 = self.drive_data["HA_lan_sub_int"][1]

    def test_tc04_cfd_ping_partner_ha_interface(self):
        ha_data = getGmsRestSession(GmsRestURL.HAGROUPS)
        assert_true(ha_data, "Pls run vrf setup method to configure edge ha.")
        # use setup method to configure HA
        self.sendallTraffic(src=self.sp2, dst=self.sp1, src_ip=self.ha_dst_int_ecvb, dst_ip=self.ha_src_int_ecva, src_type='sp', dst_type='sp',
                            ping_int=self.ha_sub_int_101, ping_sp=True, ping=False)

        default_seg_id = self.get_segment_id(segment=self.vrfs[0])
        default_seg = self.vrfs[0] + " (" + str(default_seg_id) + ")"
        default_zone = self.zones[0] + " (" + str(default_seg_id) + ")"

        expected_segment_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value':'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': self.ha_sub_int_101},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'pass-through-unshaped ({})'.format(self.ha_sub_int_101)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'SELF {}'.format(self.ha_sub_int_101)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': default_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}]

        expected_segment_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.ha_sub_int_101},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'pass-through-unshaped ({})'.format(self.ha_sub_int_101)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'SELF {}'.format(self.ha_sub_int_101)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': default_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}]

        assert_true(self.verifyFlowDetail(src_ip=self.ha_dst_int_ecvb, dst_ip=self.ha_src_int_ecva, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.ha_dst_int_ecvb, dst_ip=self.ha_src_int_ecva, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp2))

        self.sendallTraffic(src=self.sp1, dst=self.sp2, src_ip=self.ha_dst_int_ecva, dst_ip=self.ha_src_int_ecvb, src_type='sp', dst_type='sp',
                            ping_int=self.ha_sub_int_102, ping_sp=True, ping=False)

        expected_segment_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': self.ha_sub_int_102},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'pass-through-unshaped ({})'.format(self.ha_sub_int_102)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'SELF {}'.format(self.ha_sub_int_102)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': default_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}]

        expected_segment_flow_details_sp4 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': self.ha_sub_int_102},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'pass-through-unshaped ({})'.format(self.ha_sub_int_102)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'SELF {}'.format(self.ha_sub_int_102)},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': default_seg},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Implicit Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': default_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': default_zone}]

        assert_true(self.verifyFlowDetail(src_ip=self.ha_dst_int_ecva, dst_ip=self.ha_src_int_ecvb, sp=self.sp1, port=0,
                                          multiple_details=True,expected_flow_details=expected_segment_flow_details_sp3))
        assert_true(self.verifyFlowDetail(src_ip=self.ha_dst_int_ecva, dst_ip=self.ha_src_int_ecvb, sp=self.sp2, port=0,
                                          multiple_details=True, expected_flow_details=expected_segment_flow_details_sp4))

    # below method override here from system_vxoa_temp.py file to avoid getFlowDetailRest method call in feature specific temp file.
    def getFlowDetailRest(self, port=None, index=0, src_ip=None, dst_ip=None, dst_domain=None, sp=None):
        """
        Get flow details from rest api by specifying src/dst ip and port.
        """
        if src_ip is None:
            src_ip = self.src_ip
        if dst_ip is None:
            dst_ip = self.dst_ip
        if sp is None:
            sp = self.sp
        #assert port is not None, "Please provide valid port"
        if dst_domain is None:
            self.step.genInfo("Fetching flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_ip, port))
        else:
            self.step.genInfo("Fetching flow details(src: %s, dst: %s, port: %s)." % (src_ip, dst_domain, port))
        flow = sorted(self.flows, key=lambda x: x[0])[index]
        details = {}
        # fetching flow with flow id and seq id
        raw_info = applianceGetBySp(RestURL.FLOW_DETAILS2 % (flow[0], flow[1]), sp)
        for info in raw_info:
            for tab in list(info.keys()):
                tab = str(tab).strip()
                details[tab] = {}
                for sec in list(info[tab].keys()):
                    sec = str(sec).strip()
                    details[tab][sec] = {}
                    for dtl in info[tab][sec]:
                        for key in list(dtl.keys()):
                            details[tab][sec][str(key).strip()] = ' '.join(str(dtl[key]).replace('<br>', ' ').split())
        self.step.genInfo("Flow Detail Rest info: %s" % details)
        return details

    def tearDown_Case(self):
        applianceCliToShell(self.allspsessions[0])
        self.spsession[self.sp_names[0]].execute("pkill ping")
        applianceShellToCli(self.allspsessions[0])
        applianceCliToShell(self.allspsessions[1])
        self.spsession[self.sp_names[1]].execute("pkill ping")
        applianceShellToCli(self.allspsessions[1])
