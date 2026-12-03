import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.ids_ips_backhaul_tfc,
    pytest.mark.test_ips_inline_internet_backhaul_hairpin_match_rule
]
class TestIpsInlineInternetBackhaulHairPinMatchRule(SystemVxoaIDSIPSTemp, TestCase):
    """
    configure ids and verify the backhaul internet traffic with ids enabled and between default to default zbf
    test with match rule
    VXOA-XXXXX
    Category/group:Security
    Feature:IDS/IPS

    author: ddaneswari
    Steps:
      1. Configure ips-inline and ao BIOs
      2. Create route 0.0.0.0/0 on SP2
      3. Set IDS/IPS mode to "IPS"
      4. Apply Default signature profile to appliances
      5. Add security policy to inspect traffic for src_zone="Default", dst_zone="Default"
      6. Send traffic backhaul internet taffic with malicious taffic
      7. Verify flow details - verify flow fields
    """

    def init(self):
        self.tfc = "icmp"
        self.port = '0'
        self.bytes = "54" #default size
        self.dest_ip = (lab_credentials.get('ip_0385'))


    def test_ips_inline_internet_backhaul_hairpin_match_rule(self):
        self.bio_config = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION)
        self.bio_config_dup = copy.deepcopy(self.bio_config)
        self.bio_config_dup["1"]["0"]['internetPolicy']['policyList'] = ['backhaul_via_overlay', "local_breakout"]
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.bio_config_dup)

        
        self.spsessions[1].execute(("subnet 0.0.0.0/0 nexthop 0.0.0.0 interface default metric 50")) #here zonne will be None
        #self.create_static_route(self.sp2, subnet="0.0.0.0/0", nhop="0.0.0.0", metric=50, zone_id=0)
        time.sleep(30)
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile="Default")
        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment="Default", dst_segment="Default",action="inspect")
        self.pattern, self.rule_id = "ETPRO MALWARE Win32/Viking.GN ICMP Echo Request", "2804962"
        self.spsessions[0].execute("show subnet")

        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(sp=self.sp2['name'], expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp2['name'])


        self.step.genStep("Send malicious traffic")
        icmp_pkts_count = 1
        bytes_sent = self.send_icmp(mode='malicious',src_sess=self.src_sess1, pkts= icmp_pkts_count, dest_ip=self.dest_ip, pkt_loss="100%")
        self.spsessions[0].execute('active-flows reset-all')
        time.sleep(30)
        no_of_matches_after_tfc = self.check_suricata_log_lines(sp=self.sp2['name'], expected_pattern=self.pattern)

        no_of_events_after_trfc = self.get_events(self.sp2['name'])
        assert_true(int(no_of_matches_after_tfc) == int(
            no_of_matches) +1, "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) == int(
            no_of_events) +1, "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))

        expected_flow_details_ecv1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'WAN routing',
             'value': "to_%s_%s" % (self.sp2['name'], self.BIO)
            },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': "Yes"
            }
        ]
        expected_flow_detail_Hairpin1 = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN1"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Reason',
             'value': "Checked by hairpin flow"
            },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Deny - IPS Drop"
             }
        ]

        expected_flow_detail_Hairpin2 = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Strict"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Deny - IPS Drop"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Drop Reason',
             'value': self.rule_id+":"+self.pattern
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'LAN routing',
             'value': "HAIRPIN2"
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Internet flow',
             'value': "Yes"
            }
        ]

        self.flow_count = 1
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details_ecv1))
        self.flow_count = 2
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, port=self.port, sp=self.sp2, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.dest_ip, port=self.port, sp=self.sp2, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_detail_Hairpin2))
        self.flow_count = 1
        self.flow_index = 0

    def clear_config(self):
        putGmsRestSession(GmsRestURL.GMS_OVERLAYS_CONFIG_REGION, self.bio_config)
        self.delete_static_routes(self.sp2)

        
