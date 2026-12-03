import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc01_bios_acl_key_user
]
class TestTC01BIOSACLKEYUSER(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73474: Verify Match Criteria for BIOS using the new clearpass ACL keys - Username
    and verify that after timeout, entries are not used for matching ACL
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Create BIO with match criteria username.
        6. Change BIO order to ensure new BIO has precedence over 'Default' BIO added in setup.
        6. Start traffic from windows VM1.
        7. Verify flow exists and the user details tab is populated in flow.
        8. Connect windowsVM2 to AP-wifi with 802.1x authentication(different username).
        9. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        10. Start the traffic from windows VM2 and Verify flow exists and matches to Default tunnel and user details tab is populated in flows.
        11. Disconnect windows VM1 from wifi.
        12. Set default timeout of radius learned values to 300 secs(default value is 3600 secs.)
        13. Reboot appliance for this change to take effect
        14. Connect windows VM1 to AP-wifi with 802.1x authentication.
        15. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        16. Disable Radius snooping on Appliance,
            to make sure entries do not get updated with Accounting messages sent every minute.
        17. Wait for timeout period to make sure entries are expired.
        18. Verify the entries are removed.
        19. 10. Start the traffic from windows VM1 and Verify flow exists and matches to Default tunnel and user details tab is populated in flows.

    Topology:
        Win VM1[client] --------- Access Point ------ ECVA---------wanem----------ECVC------Switch -------TGC1[Server]
                                  /                                                 \
                                /                                                    \
                Win VM2[client]                                                    ClearPass Server
    Supported VXOA version: 9.4.2+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         radius_snooping
    """
    def init(self):
        pass

    def test_tc01_bios_acl_key_user(self):
        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        src_ip = []
        for i in [0, 1]:
            self.connect_wlan_on_windowsVM(self.windows_sess[i], self.user_wifi)
            self.verify_wlan_state(self.windows_sess[i], "connected")
            # wlan_state = self.get_wlan_state(self.windows_sess[i])
            # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
            src_ip.append(self.get_network_adapter_ip(self.windows_sess[i], adapter_name="Wireless LAN adapter Wi-Fi"))
            # VXOA-70476: With both the appliances getting authenticated simultaneously, cache entries get jumbled up
            # Below sleep time can be reduced /removed, once the issue is fixed.
            # if i == 0:
            #     self.step.genInfo("Going to sleep for 300 secs.")
            #     time.sleep(300)
        cmd = "route add %s mask %s %s" % (self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
        self.windows_sess[0].execute(cmd)
        cmd = "route add %s mask %s %s" % (self.tg_client2_route1[0], self.tg_client2_route1[1], self.tg_client2_route1[2])
        self.windows_sess[1].execute(cmd)
        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        i = 0
        for user in [self.user1, self.user2]:
            self.verify_user_details_in_cache(learned_cache, exp_vals={"User Name":user['name'], "User Role": user['role'],
                                                                       "User MAC": user['mac'], "User Group": user['group'],
                                                                       "User Vlan": user['vlan'], "User Device": user['device'],
                                                                       "VRF": "Default", "User IP": src_ip[i],
                                                                       "State": "Active"})
            i += 1

        self.createBIO_withUserAttrs(user_name=self.user1['name'])
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0], self.sps[2]])
        self.change_overlay_order()
        self.step.genInfo("Sleep for 120 secs for changes to take effect")
        time.sleep(120)
        self.verifyTunnelsUpCount(self.spsession[self.appliances[0]], 3)
        # start iperf3 server on TG TG-C1, send traffic from windows VM1
        self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[0], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "to_%s_%s" % (self.appliances[1], self.BIO)
        },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Name',
                'value': self.user1['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Role',
                'value': self.user1['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Vlan',
                'value': self.user1['vlan']
            },
            # Removed section for user device, as frequently instead of Win 10 we see NOFP in RADIUS packets.
            # As suggested by System test team and development team, we are disabling check for user device field.
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Source User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user1['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User MAC',
                'value': self.user1['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Group',
                'value': self.user1['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'Effective User Role',
                'value': self.user1['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': 'default'
            }
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[0], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromLinux(self.tg_server)

        # start iperf3 server on TG TG-C1, send traffic from windows VM2
        self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[1], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "to_%s_%s" % (self.appliances[1], 'Default')
        },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Name',
                'value': self.user2['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Role',
                'value': self.user2['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Vlan',
                'value': self.user2['vlan']
            },
            # Removed section for user device, as frequently instead of Win 10 we see NOFP in RADIUS packets.
            # As suggested by System test team and development team, we are disabling check for user device field.
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Source User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user2['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User MAC',
                'value': self.user2['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'User Group',
                'value': self.user2['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Source User Details',
                'flow_field': 'Effective User Role',
                'value': self.user2['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': 'default'
            }
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[1], dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)

        # To verify that after timeout, entries are not used for matching ACL
        # Default value is 3600secs for entries expiration.
        # For automation we are changing it to 300 secs and will revert it back to 3600secs after the test is completed
        cmd = "route delete %s" % self.tg_client1_route1[0]
        self.windows_sess[0].execute(cmd)
        self.disconnect_wlan_on_windowsVM(self.windows_sess[0])
        cmd = "internal set modify - /cn/tunneld/user_profile/config/up_expiry_timeout value uint32 300"
        self.spsession[self.appliances[0]].execute(cmd)

        try:
            self.rebootAppliance(sps=[self.sps[0]])
            self.connect_wlan_on_windowsVM(self.windows_sess[0], self.user_wifi)
            # wlan_state = self.get_wlan_state(self.windows_sess[0])
            # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
            self.verify_wlan_state(self.windows_sess[0], "connected")
            src_ip = self.get_network_adapter_ip(self.windows_sess[0], adapter_name="Wireless LAN adapter Wi-Fi")
            cmd = "route add %s mask %s %s" % (self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
            self.windows_sess[0].execute(cmd)
            learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
            self.verify_user_details_in_cache(learned_cache, exp_vals={"User Name":self.user1['name'],
                                                                       "User Role": self.user1['role'],
                                                                       "User MAC": self.user1['mac'],
                                                                       "User Group": self.user1['group'],
                                                                       "User Vlan": self.user1['vlan'],
                                                                       "User Device": self.user1['device'],
                                                                       "VRF": "Default", "User IP": src_ip,
                                                                       "State": "Active"})  # All fields to be covered.

            # Disable radius snooping so that the entry isn't updated for timeout period.
            cmd = " user-profile radius-snooping disable"
            self.spsession[self.appliances[0]].execute(cmd)

            self.step.genInfo("Going to sleep for 300 secs")
            time.sleep(300)

            # Once the entry time-outs, it will get removed in next update cycle(that happens every 600 secs.)
            # We will wait for maximum 600secs to make sure that the entry is removed.

            t = 0
            while t < 630:
                cmd = "tunbug gu4"
                output  = self.spsession[self.appliances[0]].execute(cmd)
                if self.user1['name'] in output:
                    t += 30
                    self.step.genInfo("The entry is still not removed after t secs."
                                      "\nGoing to sleep for 30secs (%s/21)" % str(t//30))
                    time.sleep(30)
                    continue
                break

            self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
            self.sendTrafficFromWndowsVM(self.windows_sess[0], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp")
            # Verify Flow Details
            expected_flow_details = [{
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Tx Action',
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
                    'value': "default"
                }
            ]
            assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=self.tg_server['datapath_ip'],
                                              sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                              expected_flow_details=expected_flow_details))
            self.stopTrafficFromWindowsVM(self.windows_sess[0])
            self.stopTrafficFromLinux(self.tg_server)
        except Exception as e:
            self.step.genInfo("Error: Something went wrong %s" % e)
            assert_true(False, "Error: Something went wrong")
        finally:
            cmd = "internal set modify - /cn/tunneld/user_profile/config/up_expiry_timeout value uint32 3600"
            self.spsession[self.appliances[0]].execute(cmd)
            cmd = "user-profile radius-snooping enable"
            self.spsession[self.appliances[0]].execute(cmd)
            cmd = "wr mem"
            self.spsession[self.appliances[0]].execute(cmd)
            self.rebootAppliance(sps=[self.sps[0]])
