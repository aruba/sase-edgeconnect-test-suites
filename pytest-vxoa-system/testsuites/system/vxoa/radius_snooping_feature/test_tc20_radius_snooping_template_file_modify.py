import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc20_radius_snooping_template_file_modify
]
class TestTC20RadiusSnoopingTemplateFileModify(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73493: Verify new fields are learnt, after modifying template files.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Gracefully logout windows VM from wifi
        6. Modify template file to add new field admin role.
        7. Connect windows VM1 to AP-wifi with 802.1x authentication.
        8. Verify the snooped radius attributes on appliance with tunbug gu4 command. Verify new field is also learnt.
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

    def test_tc20_radius_snooping_template_file_modify(self):
        self.template_filepath = "/var/opt/tms/user_profile/template"
        self.user_vlan = self.allocated_vlans[0]
        self.user_wifi = self.wifi_names[0]
        spsess = self.spsession[self.appliances[0]]
        cmd = "ls -l %s" % self.template_filepath
        applianceCliToShell(spsess)
        output = spsess.execute(cmd)
        applianceShellToCli(spsess)
        lines = output.splitlines()
        for line in lines:
            if cmd in line:
                continue
            if line.endswith(self.template_filepath):
                break
            assert_true(False, "Error: File not found on appliance")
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

        # Gracefully logout, send accounting stop message.
        cmd = "route delete %s" % self.tg_client1_route1[0]
        self.windows_sess[0].execute(cmd)
        self.disconnect_wlan_on_windowsVM(self.windows_sess[0])

        applianceCliToShell(spsess)
        cmd = "cat /dev/null > %s" % self.template_filepath
        spsess.execute(cmd)
        template_lines = ["snooping|8|mac|ip|role|user|os|group|vlan|admin_role",
                          "orch_attr|0",
                          "datatype|8|string|string|string|string|string|string|integer|string",
                          "display|8|User MAC|User IP|User Role|User Name|User Device|User Group|User Vlan|Admin Role",
                          "accounting-request|8:ip",
                          "access-request|1:user|31:mac|14823_12:os",
                          "access-accept|14823_10:group|14823_23:role|14823_1:role|14823_2:vlan|14823_4:admin_role"]

        for line in template_lines:
            output = spsess.execute("echo \"%s\" >> %s" % (line, self.template_filepath))
        applianceShellToCli(spsess)

        self.rebootAppliance(sps=[self.sps[0]])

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
                                                    "State": "Active", "Admin Role": self.user1['role']})




    def tearDown(self):
        cmd = "route delete %s" % self.tg_client1_route1[0]
        self.windows_sess[0].execute(cmd)
        self.disconnect_wlan_on_windowsVM(self.windows_sess[0])

        spsess = self.spsession[self.appliances[0]]
        applianceCliToShell(spsess)
        cmd = "cat /dev/null > %s" % self.template_filepath
        spsess.execute(cmd)
        template_lines = ["snooping|7|mac|ip|role|user|os|group|vlan",
                          "orch_attr|0",
                          "datatype|7|string|string|string|string|string|string|integer",
                          "display|7|User MAC|User IP|User Role|User Name|User Device|User Group|User Vlan",
                          "accounting-request|8:ip",
                          "access-request|1:user|31:mac|14823_12:os",
                          "access-accept|14823_10:group|14823_23:role|14823_1:role|14823_2:vlan"]

        for line in template_lines:
            output = spsess.execute("echo \"%s\" >> %s" % (line, self.template_filepath))
        applianceShellToCli(spsess)
        self.rebootAppliance(sps=[self.sps[0]])






