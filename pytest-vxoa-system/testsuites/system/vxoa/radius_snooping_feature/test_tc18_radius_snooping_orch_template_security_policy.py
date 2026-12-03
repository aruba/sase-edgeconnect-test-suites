import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc18_radius_snooping_orch_template_security_policy
]
class TestTC18RadiusSnoopingOrchTemplateSecurityPolicy(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73491: Verify Match Criteria for Orchestrator Templates security policy using the new clearpass ACL keys - multiple user fields.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Configure Orchestrator Templates security policy to allow with match criteria multiple user fields.
        6. Start traffic from windows VM1.
        7. Verify flow is denied and the user details tab is populated in flow.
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

    def test_tc18_radius_snooping_orch_template_security_policy(self):
        # # Assuming the testbed is ready
        #     1. Clearpass is configured
        #     2. Access point is configured
        #     3. Read VLAN Attribute configured on clearpass from drivedata
        #     4. Read ip-range to configure on dhcp server on appliance from drivedata
        #     5. Read wi-fi name from drivedata
        #     6. Connect to the given wi-fi
        #     7. Verify tunbug gu4 command output on appliance
        #     8. Configure BIOS with acl match criteria user role
        #     9. Start traffic
        #     10. Verify flow details and tunnels applicable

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

        data = ["securityMaps"]
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        data = {"name": "Default Template Group",
                "comment": "",
                "templates": [{"name": "securityMaps",
                               "valObject":
                                   {"data": {
                                       "map1":
                                           {"0_0": {"prio": {"1010": {"match":{"either_up_role": "auto_engineering",
                                                                               "src_up_mac": "90de80db24ed",
                                                                               "src_up_user": "newuser",
                                                                               "src_up_os": "Win 10",
                                                                               "src_up_group": "100",
                                                                               "src_up_vlan": "27"},
                                                                      "misc": {"rule": "enable","logging": "disable",
                                                                               "logging_priority": 0},
                                                                      "comment": "","gms_marked": False,
                                                                      "set": {"action": "deny"}},
                                                             "65535": {"match": {"acl": ""},
                                                                       "misc": {"rule": "enable","logging": "disable",
                                                                                "logging_priority": 0},"comment": "",
                                                                       "gms_marked": False,
                                                                       "set": {"action": "allow"}}}}}},
                                       "settings":{"map1": {"imp_fw_drop": 2}}, "options": {"merge": False,
                                                                                            "allowUnknownDestRole":True,
                                                                                            "templateApply":True}}}]}
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        data = {"templateIds": ["Default Template Group"]}
        nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(nepk1), data)
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(nepk2), data)

        self.step.genInfo("Going to sleep for 180 secs, waiting for templates to sync")
        time.sleep(180)

        # start iperf3 server on TG TG-C1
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
                'value': 'unknown'
            },
            {
                'section': 'General',
                'sub_section': 'Security',
                'flow_field': 'Map Name',
                'value': "Default to Default (0_0)"
            },
            {
                'section': 'General',
                'sub_section': 'Security',
                'flow_field': 'Reason',
                'value': "Policy"
            },
            {
                'section': 'General',
                'sub_section': 'Security',
                'flow_field': 'Action',
                'value': "Deny"
            }
        ]
        assert_true(self.verifyFlowDetail(src_ip=src_ip, dst_ip=self.tg_server['datapath_ip'],
                                          sp=self.sps[0], port=self.ports[0], multiple_details=True,
                                          expected_flow_details=expected_flow_details, ended_flow=False, end_time='5m'))
        self.stopTrafficFromWindowsVM(self.windows_sess[0])
        self.stopTrafficFromLinux(self.tg_server)

    def tearDown(self):
        # Clear Radius learned Cache.
        cmd = "user-profile delete all"
        self.spsession[self.appliances[0]].execute(cmd)
        cmd = "user-profile radius-snooping enable"
        self.spsession[self.appliances[0]].execute(cmd)
        bio_id = self.get_overlay_id(self.BIO)
        self.nepk1 = self.gmsrest.getAppliancesNepk(self.sps[0]['name'])
        self.nepk2 = self.gmsrest.getAppliancesNepk(self.sps[2]['name'])
        if bio_id:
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

        data = {"name": "Default Template Group",
                "comment": "",
                "templates": [{"name": "securityMaps",
                               "valObject":
                                   {"data": {
                                       "map1":
                                           {"0_0": {"prio": {
                                               "65535": {"match": {"acl": ""},
                                                         "misc": {"rule": "enable", "logging": "disable",
                                                                  "logging_priority": 0}, "comment": "",
                                                         "gms_marked": False,
                                                         "set": {"action": "allow"}}}}}},
                                       "settings": {"map1": {"imp_fw_drop": 2}}, "options": {"merge": False,
                                                                                             "allowUnknownDestRole": True,
                                                                                             "templateApply": True}}}]}
        postGmsRestSession(GmsRestURL.DEFAULT_TEMPLATE_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        time.sleep(180)
        data = []
        postGmsRestSession(GmsRestURL.TEMPLATE_SELECTION_TEMPLATEGROUPS % "Default%20Template%20Group", data)

        time.sleep(120)

        data = {"templateIds": []}
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(self.nepk1), data)
        postGmsRestSession(GmsRestURL.TEMPLATE_APP_ASSOCIATE_NEPK % str(self.nepk2), data)
        time.sleep(120)




