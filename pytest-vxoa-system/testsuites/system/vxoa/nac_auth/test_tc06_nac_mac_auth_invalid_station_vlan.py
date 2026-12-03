import pytest
import time
import clearpass_helper

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc06_nac_mac_auth_invalid_station_vlan
]
class TestTC06NACMacAuthInvalidStationVlan(SystemVxoaNACAuthTemp, TestCase):
    """
                VXOA-76798: Auth Type - mac: Verify that unwanted station is denied over subinterface.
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

    def test_tc06_nac_mac_auth_invalid_station_vlan(self):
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
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.configure_mac_auth(self.sp1, apply_interface=self.sub_int_1_subint)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(10)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="HELD",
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

        self.verify_self_destined_traffic_unauthenticated(self.tg_client1, self.sp1, lan_interface=self.sub_int_1_subint,
                                                        src_ip=self.tg_vlan_int_1_ip, dst_ip=self.sub_int_1_ip)
        self.verify_self_generated_traffic_unauthenticated(self.sp1, self.tg_client1, lan_interface=self.sub_int_1_subint,
                                                         src_ip=self.sub_int_1_ip, dst_ip=self.tg_vlan_int_1_ip)

    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.rule_data = {
            "type": "Authentication",
            "name": "Full-Username",
            "oper": "EQUALS",
            "old_value": ''.join(self.invalid_mac_addresses[0].split(':')),
            "value": ''.join(self.mac_addresses[0].split(':'))
        }
        self.cppm.cppm_replace_rule_exisitng_enf_policy_by_name("NAC_MAC_Policy", self.rule_data)
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

