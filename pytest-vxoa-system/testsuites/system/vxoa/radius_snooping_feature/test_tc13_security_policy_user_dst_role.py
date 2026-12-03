import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc13_security_policy_user_dst_role
]
class TestTC13SECURITYPOLICYACLUSERDSTROLE(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73486: Verify Match Criteria for security policy using the new clearpass ACL keys - dst role.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Configure security policy to allow with match criteria dst role.
        6. Start traffic from windows VM1.
        7. Verify flow is allowed and the user details tab is populated in flow.
        8. Connect windowsVM2 to AP-wifi with 802.1x authentication(different username).
        9. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        10. Start the traffic from windows VM2 and Verify flow is denied and user details tab is populated in flows.
    Topology:
        Win VM1[client] --------- Access Point ------ ECVA---------wanem----------ECVC------Switch -------TGC1[Server]
                                  /                                                 \
                                /                                                    \
                Win VM2[client]                                                   ClearPass Server
    Supported VXOA version: 9.4.2+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         radius_snooping
    """
    def init(self):
        pass

    def test_tc13_security_policy_user_dst_role(self):
        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        self.connect_wlan_on_windowsVM(self.windows_sess[0], self.user_wifi)
        # wlan_state = self.get_wlan_state(self.windows_sess[0])
        # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
        self.verify_wlan_state(self.windows_sess[0], "connected")
        src_ip = self.get_network_adapter_ip(self.windows_sess[0], adapter_name="Wireless LAN adapter Wi-Fi")
        cmd = "route add %s mask %s %s" % (
            self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
        self.windows_sess[0].execute(cmd)
        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        self.verify_user_details_in_cache(learned_cache,
                                          exp_vals={"User Name": self.user1['name'], "User Role": self.user1['role'],
                                                    "User MAC": self.user1['mac'], "User Group": self.user1['group'],
                                                    "User Vlan": self.user1['vlan'],
                                                    "User Device": self.user1['device'],
                                                    "VRF": "Default", "User IP": src_ip,
                                                    "State": "Active"})

        self.confSecurityPolicy(self.sps[0], dst_up_role="unknown", rule_action="deny")
        time.sleep(60)
        # start iperf3 server on TG TG-C1
        self.startIperf3ServerOnWindowsVM(self.windows_sess[0], port=self.ports[0])
        self.sendTrafficFromLinux(self.tg_server, src_ip, self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Rx Action',
            'value': "to_SQA-AUTO9-ECVC_Default"
        },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'Effective User Role',
                'value': "default"
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': "auto_engineering"
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Role',
                'value': "auto_engineering"
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Name',
                'value': "newuser"
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Vlan',
                'value': "27"
            }

        ]
        assert_true(self.verifyFlowDetail(src_ip=self.tg_server['datapath_ip'], dst_ip=src_ip,
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=True, end_time='5m'))

        self.stopIperf3ServerOnWindowsVM(self.windows_sess[0])
        self.stopTrafficFromLinux(self.tg_server)
