import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import re
from testsuites.system.common.system_helpers import FlowsHelpers

pytestmark = [
    pytest.mark.systemtest_vrf_IPF,
    pytest.mark.test_te_1403_ping_replies_for_L2W_from_different_lan_side_zones_mixed_ping_ids
]
class TestPingRepliesForL2wFromDifferentLanSideZonesMixedPingIds(SystemVrfIPF, TestCase):
    """
    VXOA-80465: Ping id mixed when ping replies for L2W when ping traffic initiated from different zones to same destination
    TE-1403 - Ping replies for L2W pings initiated from different LAN side Zones to same destination may be mixed up if ping ids are same in a SNAT scenario
    author: mchavda
    Category/group: CFD
    Feature: Statefull+snat
    Supported version: <redacted-ip> & above
    Test steps:
    1. Enable vrf if it is disabled.
    2. Configure deployment profile with wan interface FW mode is Statfull+snat
    3. Add new Zones with name "Trust" and "Untrust"
    4. Get new zones id and store it in a variable
    5. Update Trust zone for lan2 and Untrust zone for lan0 in deployment page
    6. Create BIO with local breakout and apply it to ECVA
    7. Add security policy to allow traffics from Trust and Untrust zones to default zone
    8. Send UDP traffic using Scapy tool from TGA2 and TGA with ICMP ID as 5
        TGA2 - nohup python3.8 TE_1403_send_traffic1.py &
        TGA - nohup python3.8 TE_1403_send_traffic2.py &
    9. Verify flow details are coming as expected
    10. Clean up the configuration in teardown
    """

    def init(self):
        self.trusted = self.all_zones[9]
        self.untrusted = self.all_zones[10]
        self.lan_zones = [self.trusted, self.untrusted]
        self.wanem_eth1_ip = self.tb_params['WANEM_DPIP1']
        self.tg_src_ip1 = self.tb_params['autovrf-tga2-eth1']
        self.tg_src_nat_ip1 = self.tb_params['SP1_APPIP']
        self.tg_src_ip2 = self.tb_params['autovrf-tga-eth1'][:-2] + "20"
        self.src_tga2 = self.tgs[0]['tgsess']
        self.all_src_sess = [self.src_tga2]
        self.interfaces = [self.dep_interfaces[0], self.dep_interfaces[1], self.dep_interfaces[4]]
        self.MPLS1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][0]])[0]
        self.INET1 = self.get_label_ids(labels=[self.drive_data['all_wan_labels'][2]])[0]
        self.vrfs = ["Default", "Default", "Default"]
        self.zones = ["Default", "Default", "Default"]
        self.fwmodes = ['StatefulSNAT', 'StatefulSNAT', "AllowAll"]
        self.te_1403_traffic_file1 = self.drive_data['te_1403_traffic_file'][0]
        self.te_1403_traffic_file2 = self.drive_data['te_1403_traffic_file'][1]
        self.src_segment = "Default (0)"
        self.dst_segment = "Default (0)"
        self.lan_interfaces = [self.dep_interfaces[3], self.dep_interfaces[4]]
        self.src_tga = createSpecificTgInfos([self.traffic_dst2], 'full')[0]['tgsess']
        self.all_src_sess.append(self.src_tga)

    def send_traffic(self):
        self.step.genStep("Send traffic from TGA2 to Wanem0-eth0 using scapy")
        self.step.genInfo("executing this on tg {} - python3.8 {}".format(self.src_tga2.session['name'],
                                                                          self.te_1403_traffic_file1))
        self.src_tga2.execute("nohup python3.8 {} &".format(self.te_1403_traffic_file1))
        self.step.genInfo("executing this on tg {} - python3.8 {}".format(self.src_tga.session['name'],
                                                                          self.te_1403_traffic_file2))
        self.src_tga.execute("nohup python3.8 {} &".format(self.te_1403_traffic_file2))

    def test_te_1403_ping_replies_for_L2W_from_different_lan_side_zones_mixed_ping_ids(self):
        vrf_enabled = getGmsRestSession(GmsRestURL.VRF_ENABLE)
        if vrf_enabled['enable'] is False:
            self.enable_vrf()
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones,
                                           fwmodes=self.fwmodes)
        self.add_zones(self.lan_zones)
        self.trusted_zone_id = self.get_zone_id_vrf(segment_name="Default", zone_name=self.trusted)
        self.untrusted_zone_id = self.get_zone_id_vrf(segment_name="Default", zone_name=self.untrusted)
        time.sleep(30)
        self.update_deployment_profile_vrf(self.sp1, all_update=False, interfaces=self.lan_interfaces, vrfs=self.vrfs[:-1],
                                           zones=self.lan_zones, zone_update=True)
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
        trust_to_default_id = "{}_0".format(self.trusted_zone_id)
        untrust_to_default_id = "{}_0".format(self.untrusted_zone_id)
        security_policy_data = {
           "data": {
              "map1": {
                 trust_to_default_id: {
                    "prio": {
                       "10": {
                          "match": {"acl": ""},
                          "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0},
                          "comment": "",
                          "gms_marked": False,
                          "set": {"action": "allow"}
                       },
                       "65535": {
                          "match": {"acl": ""},
                          "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0},
                          "comment": "",
                          "gms_marked": False,
                          "set": {"action": "deny"}
                       }
                    }
                 },
                 untrust_to_default_id: {
                    "prio": {
                       "10": {
                          "match": {"acl": ""},
                          "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0},
                          "comment": "",
                          "gms_marked": False,
                          "set": {"action": "allow"}
                       },
                       "65535": {
                          "match": {"acl": ""},
                          "misc": {"rule": "enable", "logging": "disable", "logging_priority": 0},
                          "comment": "",
                          "gms_marked": False,
                          "set": {"action": "deny"}
                       }
                    }
                 }
              }
           },
           "options": {"merge": False, "templateApply": False}
        }
        self.addSecurityPolicy_GMS(self.sp1, policy_data=security_policy_data)
        time.sleep(150)
        map_name1 = "{} to {} ({}_{})".format(self.trusted, "Default", self.trusted_zone_id, '0')
        map_name2 = "{} to {} ({}_{})".format(self.untrusted, "Default", self.untrusted_zone_id, '0')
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '20001 (ACL: 1000)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': 'Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action',
             'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action',
             'value': 'Passthrough_MPLS1_Catchall'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': 'Passthrough_MPLS1_Catchall (wan0)'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan2'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone',
             'value': "{} ({})".format(self.untrusted, self.untrusted_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name2},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': "10"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'NATed Source IP',
             'value': self.tg_src_nat_ip1},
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone',
             'value': "{} ({})".format(self.trusted, self.trusted_zone_id)},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name1},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': "10"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Source Segment', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'Dest Segment', 'value': "Default (0)"},
            {'section': 'General', 'sub_section': 'Segments', 'flow_field': 'NATed Source IP', 'value': self.tg_src_nat_ip1},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT type', 'value': 'source-nat'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT direction', 'value': 'outbound'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT IP', 'value': self.tg_src_nat_ip1},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Original IP', 'value': self.tg_src_ip2},
            # {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'NAT ID', 'value': '<Some random number>'},   # Must have some random number other than 5
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': org_id_key, 'value': '5'},
            {'section': 'NAT', 'sub_section': 'WAN SNAT', 'flow_field': 'Stateful-SNAT-Exception', 'value': 'No'}
        ]
        self.step.genStep("Add Inbound Port Forwarding rule for the traffic ingress to wan port")
        self.step.genStep("Send traffic from LAN to WAN destined to wan interface of appliance")
        self.send_traffic()
        assert_true(self.verifyFlowDetail(src_ip=self.tg_src_ip1, dst_ip=self.wanem_eth1_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details))
        assert_true(self.verifyFlowDetail(src_ip=self.tg_src_ip2, dst_ip=self.wanem_eth1_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details2))

    def tearDown(self):
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.deleteSecurityPolicy(sp=self.sp1, policy='default', src_zone=self.trusted, dst_zone="Default",
                                      src_segment="Default", dst_segment="Default")
        postGmsRestSession(GmsRestURL.ZONES, {})
        self.step.genInfo("Restore settings as part of Tear down process.")
        self.src_tga2.execute("pkill -f {}".format(self.te_1403_traffic_file1))
        self.src_tga.execute("pkill -f {}".format(self.te_1403_traffic_file2))
        self.resetFlows()
        for src_sess in self.all_src_sess:
            src_sess.close()
        for dst_sess in self.all_dst_sess:
            dst_sess.close()
        list(map(lambda x: x.execute("write memory"), self.allspsessions))
        list(map(lambda x: x.close(), self.allspsessions))
