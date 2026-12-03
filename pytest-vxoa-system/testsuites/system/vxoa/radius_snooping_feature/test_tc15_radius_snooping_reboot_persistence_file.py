import pytest
import re
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc15_radius_snooping_reboot_persistence_file
]
class TestTC15RADIUSSNOOPINGREBOOTPERSISTENCEFILE(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73488: Verify Match Criteria for security policy using the new clearpass ACL keys - user mac.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Wait for 600 secs to make sure learned values are written in persistence file.
        6. Disable radius snooping to ensure no new values are learned.
        7. Reboot appliance, verify values are learnt from the persistent file.
        6. Start traffic from windows VM1.
        7. Verify flow is allowed and the user details tab is populated in flow.
        8. Empty persistence file and wait for 10mins to make sure values get dumped in the file.
        9. Reboot Appliance and verify values are learnt from the persistent file.
        10. Start traffic from windows VM1.
        11. Verify flow is allowed and the user details tab is populated in flow.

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

    def test_tc15_radius_snooping_reboot_persistence_file(self):
        self.createBIO_withUserAttrs(user_name="newuser")
        self.applyBIO(BIO="Catchall", sps=[self.sps[0], self.sps[2]])
        self.change_overlay_order()
        time.sleep(120)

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

        # Wait for 10mins to make sure that learned values get written in persistence file.
        i = 1
        while i <= 10:
            cmd = "cat /var/opt/tms/user_profile/persistence_file"
            applianceCliToShell(self.spsession[self.appliances[0]])
            output = self.spsession[self.appliances[0]].execute(cmd)
            applianceShellToCli(self.spsession[self.appliances[0]])
            if 'newuser' in output:
                break
            self.step.genInfo("Going to sleep for 60secs : %s/10" % i)
            time.sleep(60)
            i += 1
        else:
            assert_true("False", "Error: Learned values were not dumped to persistence file in 600secs.")

        # Disabling any new radius snooping to make sure no new entries are learnt
        # This will ensure learned values are populated from persistence file
        cmd = "user-profile radius-snooping disable"
        self.spsession[self.appliances[0]].execute(cmd)
        self.spsession[self.appliances[0]].execute('wr mem')
        time.sleep(30)

        self.rebootAppliance(sps=[self.sps[0]])

        val = ""
        output = self.spsession[self.appliances[0]].execute(" internal q i s /cn/tunneld/user_profile/config")
        match = re.search(r'up_is_snooping_enabled\s+=\s+(\S+)\s+.*', output)
        if match:
            val = match.group(1)
        assert_true(val == 'false', "Error: Radius snooping got enabled after reboot")
        self.step.genInfo("Wait for 60 secs, to make sure values are learnt from persistence file")
        time.sleep(60)
        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        self.verify_user_details_in_cache(learned_cache,
                                          exp_vals={"User Name": self.user1['name'], "User Role": self.user1['role'],
                                                    "User MAC": self.user1['mac'], "User Group": self.user1['group'],
                                                    "User Vlan": self.user1['vlan'],
                                                    "User Device": self.user1['device'],
                                                    "VRF": "Default", "User IP": src_ip,
                                                    "State": "Active"})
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
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        cmd = "echo > /var/opt/tms/user_profile/persistence_file"
        applianceCliToShell(self.spsession[self.appliances[0]])
        self.spsession[self.appliances[0]].execute(cmd)
        applianceShellToCli(self.spsession[self.appliances[0]])


        # Wait for 10mins to make sure that learned values get written in persistence file.
        i = 1
        while i <= 10:
            cmd = "cat /var/opt/tms/user_profile/persistence_file"
            applianceCliToShell(self.spsession[self.appliances[0]])
            output = self.spsession[self.appliances[0]].execute(cmd)
            applianceShellToCli(self.spsession[self.appliances[0]])
            if self.user1['name'] in output:
                break
            self.step.genInfo("Going to sleep for 60secs : %s/10" % i)
            time.sleep(60)
            i += 1
        else:
            assert_true("False", "Error: Learned values were not dumped to persistence file in 600secs.")

        self.rebootAppliance(sps=[self.sps[0]])

        self.step.genInfo("Wait for 60 secs, to make sure values are learnt from persistence file")
        time.sleep(60)

        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        self.verify_user_details_in_cache(learned_cache,
                                          exp_vals={"User Name": self.user1['name'], "User Role": self.user1['role'],
                                                    "User MAC": self.user1['mac'], "User Group": self.user1['group'],
                                                    "User Vlan": self.user1['vlan'],
                                                    "User Device": self.user1['device'],
                                                    "VRF": "Default", "User IP": src_ip,
                                                    "State": "Active"})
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
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))
