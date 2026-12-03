import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc17_radius_snooping_lan_to_lan_traffic
]
class TestTC17RadiusSnoopingLanToLanTraffic(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73490: Verify Match Criteria for lan to lan Traffic.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Configure BIO with match criteria user name.
        6. Start traffic from windows VM1, server on windows VM2.
        7. Verify flow is allowed and the user details tab is populated in flow.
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

    def test_tc17_radius_snooping_lan_to_lan_traffic(self):
        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        src_ip = []
        for i in [0, 1]:
            self.connect_wlan_on_windowsVM(self.windows_sess[i], self.user_wifi)
            # wlan_state = self.get_wlan_state(self.windows_sess[i])
            # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
            self.verify_wlan_state(self.windows_sess[i], "connected")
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
        cmd = "route add %s mask %s %s" % (
        self.tg_client1_route2[0], self.tg_client1_route2[1], self.tg_client1_route2[2])
        self.windows_sess[0].execute(cmd)
        cmd = "route add %s mask %s %s" % (
        self.tg_client2_route2[0], self.tg_client2_route2[1], self.tg_client2_route2[2])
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

        self.startIperf3ServerOnWindowsVM(self.windows_sess[1], port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[0], src_ip[1], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "pass-through-unshaped"
        },
            {
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Overlay',
                'value': self.BIO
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
                'flow_field': 'User Name',
                'value': self.user2['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Role',
                'value': self.user2['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Vlan',
                'value': self.user2['vlan']
            },
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Destination User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user2['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User MAC',
                'value': self.user2['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Group',
                'value': self.user2['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': self.user2['role']
            },
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[0], dst_ip=src_ip[1],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)

        self.startIperf3ServerOnWindowsVM(self.windows_sess[0], port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[1], src_ip[0], self.ports[0], protocol="tcp")
        # Verify Flow Details
        expected_flow_details = [{
            'section': 'General',
            'sub_section': 'Route',
            'flow_field': 'Tx Action',
            'value': "pass-through-unshaped"
        },
            {
                'section': 'General',
                'sub_section': 'Route',
                'flow_field': 'Overlay',
                'value': 'Default'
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
                'flow_field': 'User Name',
                'value': self.user1['name']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Role',
                'value': self.user1['role']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Vlan',
                'value': self.user1['vlan']
            },
            # {
            #     'section': 'User Details',
            #     'sub_section': 'Destination User Details',
            #     'flow_field': 'User Device',
            #     'value': self.user1['device']
            # },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User MAC',
                'value': self.user1['mac']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'User Group',
                'value': self.user1['group']
            },
            {
                'section': 'User Details',
                'sub_section': 'Destination User Details',
                'flow_field': 'Effective User Role',
                'value': self.user1['role']
            },
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip[1], dst_ip=src_ip[0],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))


