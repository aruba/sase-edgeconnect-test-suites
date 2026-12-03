import pytest
import time
import clearpass_helper
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc23_radius_snooping_clearpass_role_change
]
class TestTC23RadiusSnoopingClearpassRoleChange(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73495: Verify new match criteria is applied if there is a role change triggered from change in  clearpass configuration
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Configure new role on orchestrator
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Create BIO with match criteria user role.
        6. Start traffic from windows VM1.
        7. Verify flow exists and the user details tab is populated in flow.
        8. Assign new role to user1 on clearpass server.
        9. Verify ongoing flow details, it should not have changed.
        10. Stop traffic from windows VM1
        11. Fetch the session for user1 and reauthorize it on clearpass, so as to new role to take effect.
        12. Verify new role is learnt in the snooped radius attributes on appliance with tunbug gu4 command.
        13. Start traffic from windows VM1.
        14. Verify flow exists through default bio tunnel and the user details tab is populated in flow.

    Topology:
        Win VM1[client] --------- Access Point ------ ECVA---------wanem----------ECVC------Switch -------TGC1[Server]
                                  /                                                  \
                                /                                                     \
                Win VM2[client]                                                    ClearPass Server
    Supported VXOA version: 9.4.2+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         radius_snooping
    """
    def init(self):
        pass

    def test_tc23_radius_snooping_clearpass_role_change(self):
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        role_data = {"0": {"role_str": "default", "gpid": 0, "id": "0"},
                     "1": {"role_str": "unknown", "gpid": 65535, "id": "1"},
                     "2": {"role_str": self.user2['role'], "gpid": self.user2['group'], "id": "2"},
                     "3": {"role_str": self.user1['role'], "gpid": self.user1['group'], "id": "3"},
                     "4": {"role_str": "auto_newrole", "gpid": 300, "id": "4"},
                     }
        postGmsRestSession(GmsRestURL.ROLES, role_data)
        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        self.connect_wlan_on_windowsVM(self.windows_sess[0], self.user_wifi)
        # wlan_state = self.get_wlan_state(self.windows_sess[0])
        # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
        self.verify_wlan_state(self.windows_sess[0], "connected")
        src_ip = self.get_network_adapter_ip(self.windows_sess[0], adapter_name="Wireless LAN adapter Wi-Fi")

        cmd = "route add %s mask %s %s" % (self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
        self.windows_sess[0].execute(cmd)

        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])

        self.verify_user_details_in_cache(learned_cache, exp_vals={"User Name":self.user1['name'], "User Role": self.user1['role'],
                                                                   "User MAC": self.user1['mac'], "User Group": self.user1['group'],
                                                                   "User Vlan": self.user1['vlan'], "User Device": self.user1['device'],
                                                                   "VRF": "Default", "User IP": src_ip,
                                                                   "State": "Active"})

        self.createBIO_withUserAttrs(user_role=self.user1['role'])
        self.applyBIO(BIO=self.BIO, sps=[self.sps[0], self.sps[2]])
        self.change_overlay_order()
        self.step.genInfo("Sleep for 120 secs for changes to take effect")
        time.sleep(120)
        self.verifyTunnelsUpCount(self.spsession[self.appliances[0]], 3)
        # start iperf3 server on TG TG-C1, send traffic from windows VM1
        self.startIperf3ServerOnLinux(self.tg_server, port=self.ports[0])
        self.sendTrafficFromWndowsVM(self.windows_sess[0], self.tg_server['datapath_ip'], self.ports[0], protocol="tcp", runtime="480")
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

        self.cppm.update_user_role("newuser", "auto_newrole")
        self.step.genInfo("Going to sleep for 60 secs")
        time.sleep(60)
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details))

        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromLinux(self.tg_server)
        cmd = "route delete %s" % self.tg_client1_route1[0]
        self.windows_sess[0].execute(cmd)

        sessid = self.cppm.get_session_id(self.user1['name'])
        data = self.cppm.reauthorize_session_id(sessid)
        profile = data['profiles'][0]
        self.cppm.confirm_reauthorize_session_id(sessid, profile)
        self.step.genInfo("Going to sleep for 60 secs")
        time.sleep(60)

        # wlan_state = self.get_wlan_state(self.windows_sess[0])
        # assert_true(wlan_state == "connected", "WLAN could not be connected on windows VM")
        self.verify_wlan_state(self.windows_sess[0], "connected")
        src_ip = self.get_network_adapter_ip(self.windows_sess[0], adapter_name="Wireless LAN adapter Wi-Fi")

        cmd = "route add %s mask %s %s" % (
        self.tg_client1_route1[0], self.tg_client1_route1[1], self.tg_client1_route1[2])
        self.windows_sess[0].execute(cmd)

        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])

        self.verify_user_details_in_cache(learned_cache,
                                          exp_vals={"User Name": self.user1['name'], "User Role": 'auto_newrole',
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
            'value': "to_%s_%s" % (self.appliances[1], 'Default')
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
                'value': 'auto_newrole'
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
                'value': 'auto_newrole'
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

    def tearDown(self):
        role_data = {"0": {"role_str": "default", "gpid": 0, "id": "0"},
                     "1": {"role_str": "unknown", "gpid": 65535, "id": "1"},
                     "2": {"role_str": self.user2['role'], "gpid": self.user2['group'], "id": "2"},
                     "3": {"role_str": self.user1['role'], "gpid": self.user1['group'], "id": "3"}
                     }
        postGmsRestSession(GmsRestURL.ROLES, role_data)
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        self.cppm.update_user_role(self.user1['name'], self.user1['role'])
        # Clear Radius learned Cache.
        cmd = "user-profile delete all"
        self.spsession[self.appliances[0]].execute(cmd)
        cmd = "user-profile radius-snooping enable"
        self.spsession[self.appliances[0]].execute(cmd)
        bio_id = self.get_overlay_id(self.BIO)
        if bio_id:
            self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
            self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
            self.gmsrest.removeApplyOverlay(nepk=self.nepk1, overlayid=bio_id)
            self.gmsrest.removeApplyOverlay(nepk=self.nepk2, overlayid=bio_id)
            self.gmsrest.delOverlays(id=bio_id)
        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromWindowsVM(self.windows_sess[1])
        self.stopTrafficFromLinux(self.tg_server)
        for winsess in self.windows_sess:
            cmd = "route delete %s" % self.tg_client1_route1[0]
            winsess.execute(cmd)
            self.disconnect_wlan_on_windowsVM(winsess)




