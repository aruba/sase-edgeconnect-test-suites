import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_te_1362_ping_replies_for_L2W_from_same_host_mixed_ping_ids
]
class TestPingRepliesForL2wFromSameHostMixedPingIds(SystemVrfIPF, TestCase):
    """
    VXOA-80464: Ping id mixed when ping replies for L2W when ping traffic initiated from different hosts to same destination
    TE-1362 - Ping replies for L2W pings initiated from different hosts to same destination may be mixed up if ping ids are same in a SNAT scenario
    author: mchavda
    Category/group: CFD
    Feature: Statefull+snat
    Supported version: <redacted-ip> & above
    Test steps:
    1. Enable vrf if it is disabled.
    2. Configure deployment profile with wan0 & wan1 interfaces labels, FW mode is Statfull+snat
    3. Create BIO with local breakout and apply it to ECVA
    4. Send UDP traffic using Scapy tool from TGA2 with ICMP ID as 5
        nohup python3.8 TE_1362_send_traffic1.py &
        nohup python3.8 TE_1362_send_traffic2.py &
    5. Verify flow details are coming as expected
    6. Clean up the configuration in teardown
    """
    def init(self):
        self.wanem_eth1_ip = self.tb_params['WANEM_DPIP1']
        self.tg_src_ip1 = self.tb_params['autovrf-tga2-eth1']
        self.tg_src_nat_ip1 = self.tb_params['SP1_APPIP']
        self.tg_src_ip2 = self.tb_params['autovrf-tga2-eth1'][:-1] + "1"
        self.src_tga2 = self.tgs[0]['tgsess']
        self.all_src_sess = [self.src_tga2]
        self.interfaces = [self.dep_interfaces[0], self.dep_interfaces[1], self.dep_interfaces[4]]
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])[0]
        self.INET1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][2]])[0]
        self.vrfs = ["Default", "Default", "Default"]
        self.zones = ["Default", "Default", "Default"]
        self.fwmodes = ['StatefulSNAT', 'StatefulSNAT', "AllowAll"]
        self.labels = [self.all_wan_labels[0], self.all_wan_labels[2], "NoLabel"]
        self.te_1362_traffic_file1 = self.drive_data['te_1362_traffic_file'][0]
        self.te_1362_traffic_file2 = self.drive_data['te_1362_traffic_file'][1]
        self.src_segment = "Default (0)"
        self.dst_segment = "Default (0)"

    def send_traffic(self):
        self.step.genStep("Send traffic from TGA2 to Wanem0-eth0 using scapy")
        self.step.genInfo("executing this on tg {} - python3.8 {}".format(self.src_tga2.session['name'],
                                                                          self.te_1362_traffic_file1))
        self.src_tga2.execute("nohup python3.8 {} &".format(self.te_1362_traffic_file1))
        self.step.genInfo("executing this on tg {} - python3.8 {}".format(self.src_tga2.session['name'],
                                                                          self.te_1362_traffic_file2))
        self.src_tga2.execute("nohup python3.8 {} &".format(self.te_1362_traffic_file2))

    def test_te_1362_ping_replies_for_L2W_from_same_host_mixed_ping_ids(self):
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] is False:
            self.enable_vrf()
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones,
                                           fwmodes=self.fwmodes, labels=self.labels)
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": [self.MPLS1], "backup": [2]}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=[self.sp1])
        self.beyond9500 = compareApplianceVersion(self.allspsessions[0], (lab_credentials.get('ip_0439')))
        if self.beyond9500:
            nat_id_key = 'NAT ICMP ID'
            org_id_key = 'Original ICMP ID'
        else:
            nat_id_key = 'NAT ID'
            org_id_key = 'Original ID'

        expected_flow_details = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.tg_src_ip1},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.wanem_eth1_ip},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'Passthrough_MPLS1_Catchall (wan0)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.src_segment},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.dst_segment},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT type', 'value': 'source-nat'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT direction', 'value': 'outbound'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT IP', 'value': self.tg_src_nat_ip1},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Original IP', 'value': self.tg_src_ip1},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': nat_id_key, 'value': '5'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': org_id_key, 'value': '5'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Stateful-SNAT-Exception', 'value': 'No'}
        ]
        expected_flow_details2 = [
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Source IP', 'value': self.tg_src_ip2},
            {'section': 'General', 'sub_section': 'Stats', 'flow_field': 'Dest IP', 'value': self.wanem_eth1_ip},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': 'Passthrough_MPLS1_Catchall (wan0)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'ARP lan2'},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': self.src_segment},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': self.dst_segment},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT type', 'value': 'source-nat'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT direction', 'value': 'outbound'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT IP', 'value': self.tg_src_nat_ip1},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Original IP', 'value': self.tg_src_ip2},
            # {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT ID', 'value': '<Some random number>'},  # Must have some random number other than 5
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': org_id_key, 'value': '5'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Stateful-SNAT-Exception', 'value': 'No'}
        ]
        self.step.genStep("Add Inbound Port Forwarding rule for the traffic ingressing to wan port")
        self.step.genStep("Send traffic from LAN to WAN destined to wan interface of appliance")
        self.send_traffic()
        assert_true(self.verifyFlowDetail(src_ip=self.tg_src_ip1, dst_ip=self.wanem_eth1_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        assert_true(self.verifyFlowDetail(src_ip=self.tg_src_ip2, dst_ip=self.wanem_eth1_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

    def tearDown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.src_tga2.execute("pkill -f {}".format(self.te_1362_traffic_file1))
        self.src_tga2.execute("pkill -f {}".format(self.te_1362_traffic_file2))
        self.resetFlows()
        for src_sess in self.all_src_sess:
            src_sess.close()
        for dst_sess in self.all_dst_sess:
            dst_sess.close()
        list(map(lambda x: x.execute("write memory"), self.allspsessions))
        list(map(lambda x: x.close(), self.allspsessions))
