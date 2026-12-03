import pytest
import time
import clearpass_helper
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc08_nac_mac_auth_multiple_stations_invalid_vlan
]
class TestTC08NACMacAuthMultipleStationsInValidVlan(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-76799: Auth Type - mac: Verify that multiple unwanted stations are denied over subinterface.
        author: rbaranwal
        Test Steps:
            1. Configure enforcement policy to deny unwanted TG client
            2. Configure sub interface on appliance
            3. Configure VLAN on TG
            4. Configure MAC Auth on appliance subinterface
            5. Send ping traffic to remote TG/Clearpass
            6. Verify nac station is not authenticated
            7. Verify flows on orch.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc08_nac_mac_auth_multiple_stations_invalid_vlan(self):
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.mac_addresses[0].split(':')),
            "value": ''.join(self.invalid_mac_addresses[0].split(':'))
        }
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.configureVlanOnTG(self.tg_client2, self.tg_vlan_int_3_vlan, self.tg_vlan_int_3_int, self.tg_vlan_int_3_ip,
                               self.tg_vlan_int_3_gw, dst_net=self.tg_vlan_int_3_route)
        self.configure_mac_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        for j in [0, 1]:
            if j == 0:
                self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
            else:
                self.sendPingTraffic(self.tg_client2, self.remote_dst_ip)
            time.sleep(10)
            self.verify_nac_station_state(self.sp1, self.mac_addresses[j], pae_state="HELD",
                                          eap_state="FAILURE2 (UNAUTHORIZED)",
                                          auth_type="MAC")
        expected_flow_details = [
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Action',
             'value': 'Policy Drop'
             },
            {'section': 'General',
             'sub_section': 'Route',
             'flow_field': 'Tx Reason',
             'value': 'Dropped - MAC Not authenticated'
             }
        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_1_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))
        assert_true(self.verifyFlowDetail(src_ip=self.tg_vlan_int_3_ip, dst_ip=self.remote_dst_ip,
                                          sp=self.sp1, port=0, multiple_details=True,
                                          expected_flow_details=expected_flow_details))

    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.abortPingTraffic(self.tg_client2)
        self.remove_nac_config(self.sp1)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':')),
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.removeVlanOnTG(self.tg_client3, self.tg_vlan_int_3_vlan, self.tg_vlan_int_3_int, self.tg_vlan_int_3_ip)
        for tg in [self.tg_client1, self.tg_client2]:
            tg['tgsess'].execute("route add -net %s gw %s" % (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])



