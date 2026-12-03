import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ips_inline,
    pytest.mark.test_ips_inline_wan_to_lan_traffic_match_rule
]
class TestIpsInlineWanToLanTrafficMatchRule(SystemVxoaIDSIPSTemp, TestCase):
    """
    TE-1378: IDS/IPS WAN to LAN Traffic
    Verify IPS inline on default segment run wanem to tg trfc (WAN to LAN traffic) to match idsips rule
    
    Category/group:Security
    Feature:IDS/IPS
    
    Steps:
    1. Configure ips inline and apply default profile
    2. Run traffic between wanem and tga2 to match idsips rule
    3. Verify flows and alerts
    
    author: npadala
    """

    def init(self):
        self.tfc = "http"
        self.port = '80'
        self.dest_ip = ''
        self.profile_name = "Default"
        self.src_sess1 = self.wanem_session
        self.all_src_sess.append(self.src_sess1)
        self.dst_sess1 = self.tgs[0]['tgsess']

    def test_ips_inline_wan_to_lan_traffic_match_rule(self):
        self.update_deployment_profile_vrf(sp=self.sp1, all_update=False, only_vrf_update=True,
                                           interfaces=[self.sp1_intf_to_tg], vrfs=["Default"], zones=["Default"])
        self.apply_ids_ips(mode='ips_inline')
        self.apply_signature_profile_to_appliance(profile=self.profile_name)
        self.verify_ids_ips_state(mode='ips_inline')
        self.verify_appliance_signature_profile(profile=self.profile_name)
        self.content, self.pattern, self.rule_id = self.get_rule_keyword(self.tfc, "drop", self.sp1['name'],self.profile_name)
        dst_seg = src_seg = "Default (0)"
        src_zone = dst_zone = "Default (0)"
        
        expected_flow_details = [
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
             'flow_field': 'Source Zone',
             'value': src_zone
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Dest Zone',
             'value': dst_zone
             }
            ]
        self.flow_index = -1   # Always interested in the last flow
        no_of_matches = self.check_suricata_log_lines(expected_pattern=self.pattern)
        no_of_events = self.get_events(self.sp1['name'])
        #send tfc
        self.step.genStep("Send traffic, iperf server with http port and curl client")
        logging.info(f"iperf -s -p {self.port} &")
        self.dst_sess1.execute(f"iperf -s -p {self.port} &")
        time.sleep(5)
        logging.info(f"curl -v -A {self.content}  {self.flow_dst_ip3} &")
        self.src_sess1.execute(f"curl -v -A {self.content}  {self.flow_dst_ip3} &")
        time.sleep(30)
        self.spsessions[0].execute('active-flows reset-all')
        # verify suricata log file
        no_of_matches_after_tfc = self.check_suricata_log_lines(expected_pattern=self.pattern)
        ecos_info = {
                "mode": "ips-inline",
                "src-vrf": 'Default',
                "dst-vrf": 'Default',
                "src-zone": 'Default',
                "dst-zone": 'Default'
        }

        self.verify_ecos_info(self.sp1['name'], ecos_info)
        #verify events
        no_of_events_after_trfc = self.get_events(self.sp1['name'])
        assert_true(int(no_of_matches_after_tfc) > int(
            no_of_matches), "Alert lines found after scan %s and Alert lines found before %s" % (
        no_of_matches_after_tfc, no_of_matches))
        assert_true(int(no_of_events_after_trfc) > int(
            no_of_events), "Events found after scan %s and events found before %s" % (
            no_of_events_after_trfc, no_of_events))

        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', multiple_details=True, expected_flow_details=expected_flow_details))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Outbound Ratio", value=''))
        assert_false(self.verifyFlowDetail(src_ip=self.flow_src_ip3, dst_ip=self.flow_dst_ip3, port=self.port, sp=self.sp1, ended_flow=True, end_time='5m', section='General',sub_section='Stats', flow_field="Inbound Ratio", value=''))

    def clear_config(self):
        self.dst_sess1.execute("killall -9 iperf")