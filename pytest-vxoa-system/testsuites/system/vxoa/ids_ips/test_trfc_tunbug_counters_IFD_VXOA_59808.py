import pytest
import time
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.cli_dependency import *

pytestmark = [
    pytest.mark.systemtest_ids_ips,
    pytest.mark.test_trfc_tunbug_counters_IFD_VXOA_59808
]
class TestTrfcIFDVXOA59808(SystemVxoaIDSIPSTemp, TestCase):
    """
    VXOA-59808 : Suricata: tunbug gw is not clearing the tunbug gu counters completely
    VXOA-XXXXX
    Steps:
    Disable VRF
    Configure ips and apply default profile
    BIO configured with mesh topology in setup case itself, check if it configured as mesh or not.
    Apply two non default zones to appliances
    Add security policy to inspect traffic between non default zones.
    run tunbug gv and fetch packets sent counter
    tun tunbug gw to reset counters and verify
    run tunbug gv again to get packets fetch sent counters before traffic
    Run traffic between tgs
    run tunbug gv again to get packets fetch sent counters after traffic and verify the same.
    Verify flows
    Clear configuration

    author: ddaneswari
    """

    def init(self):
        self.new_zones = ["Zone5", "Zone6"]
        self.interfaces = [self.sp1_intf_to_tg, self.sp2_intf_to_tg] #sp1 and sp2 interface

    def test_trfc_tunbug_counters_IFD_VXOA_59808(self):
        self.disable_vrf()
        self.apply_ids_ips(mode='ips_lookaside')
        self.apply_signature_profile_to_appliance(profile="Default")
        self.verify_ids_ips_state(mode='ips_lookaside')
        self.verify_appliance_signature_profile(profile="Default")
        self.add_zones(zones=self.new_zones)
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True,
                                       interfaces=[self.interfaces[0]], zones=[self.new_zones[0]])
        self.update_deployment_profile(sp=self.sp2, all_update=False, zone_update=True,
                                       interfaces=[self.interfaces[1]], zones=[self.new_zones[1]])
        self.addSecurityPolicy_GMS(self.sp1, src_zone=self.new_zones[0], dst_zone=self.new_zones[1], action="inspect")
        src_zone_id = self.get_zone_id_vrf(zone_name=self.new_zones[0])
        dst_zone_id = self.get_zone_id_vrf(zone_name=self.new_zones[1])
        src_zone = self.new_zones[0] + " (" + str(src_zone_id) + ")"
        dst_zone = self.new_zones[1] + " (" + str(dst_zone_id) + ")"
        self.flow_index = -1   # Always interested in the last flow
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'IPS Mode',
             'value': "Performance"
             },
            {'section': 'General',
             'sub_section': 'Security',
             'flow_field': 'Action',
             'value': "Allow"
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

        self.step.genStep("get tunbug result")
        spsession = self.spsession[self.sp1['name']]
        tunbug_gv_res = spsession.execute("tunbug gv")
        #tunbug_gv_res1 = re.search('Packets Sent Counter:\s+(\d+)', tunbug_gv_res).group(1)
        tunbug_gv_res1 = re.findall('Packets Sent Counter.*:\s+(\d+)', tunbug_gv_res)
        #['63823505', '99140004', '0']  --> ids ips-P ips-I
        self.step.genInfo("tunbug_gv_res:\n Packets Sent Counter: " + str(tunbug_gv_res1))
        self.step.genStep("Reset counters")
        spsession.execute("tunbug gw")
        tunbug_gv_res_after_reset = spsession.execute("tunbug gv")
        #tunbug_gv_res_after_reset1 = re.search('Packets Sent Counter:\s+(\d+)', tunbug_gv_res_after_reset).group(1)
        tunbug_gv_res_after_reset1 = re.findall('Packets Sent Counter.*:\s+(\d+)', tunbug_gv_res_after_reset)
        self.step.genInfo("tunbug_gv_res:\n Packets Sent Counter: " + str(tunbug_gv_res_after_reset1))
        #assert_true(int(tunbug_gv_res1) > int(tunbug_gv_res_after_reset1), "Packets Sent Counter: is not reset")
        assert_true(int(tunbug_gv_res1[1]) > int(tunbug_gv_res_after_reset1[1]), "Packets Sent Counter: is not reset")

        tgs_name = [self.traffic_src1]
        tgs = createSpecificTgInfos(tgs_name)
        total_icmp_pkts = 1000
        ping_res = tgs[0]['tgsess'].execute("ping -f " + self.flow_dst_ip1 + " -c " + str(total_icmp_pkts))
        res = "\n".join(ping_res.split('\n')[-3:])
        self.step.genInfo(ping_res.split('\n')[-3:])
        tx_pkts, rx_pkts = re.search("(\d+) packets transmitted, (\d+) received", res).group(1,2)
        assert_equal(int(tx_pkts), total_icmp_pkts)
        total_pkts = int(tx_pkts) + int(rx_pkts)

        tunbug_gv_res_after_trfc = spsession.execute("tunbug gv")
        #tunbug_gv_res_after_trfc1 = re.search('Packets Sent Counter:\s+(\d+)', tunbug_gv_res_after_trfc).group(1)
        tunbug_gv_res_after_trfc1 = re.findall('Packets Sent Counter.*:\s+(\d+)', tunbug_gv_res_after_trfc)
        self.step.genInfo("tunbug_gv_res:\n Packets Sent Counter: " + str(tunbug_gv_res_after_trfc1))
        pkts_count = int(tunbug_gv_res_after_trfc1[1]) - int(tunbug_gv_res_after_reset1[1])
        assert_true((pkts_count - total_pkts) < 200, "Packets Sent Counter: is not incremented properly")

        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port='0', sp=self.sp1,
                                  multiple_details=True, expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))
        assert_false(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port='0', sp=self.sp1,
                                  section='General', sub_section='Stats', flow_field="Outbound Ratio", value='', ended_flow=True, end_time='5m'))
        assert_false(
            self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, port='0', sp=self.sp1,
                                  section='General', sub_section='Stats', flow_field="Inbound Ratio", value='', ended_flow=True, end_time='5m'))

    def clear_config(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True,
                                       interfaces=[self.interfaces[0]],
                                       zones=["Default"])
        self.update_deployment_profile(sp=self.sp2, all_update=False, zone_update=True,
                                       interfaces=[self.interfaces[1]],
                                       zones=["Default"])
        self.enable_vrf()
        self.delete_zones(self.new_zones)
