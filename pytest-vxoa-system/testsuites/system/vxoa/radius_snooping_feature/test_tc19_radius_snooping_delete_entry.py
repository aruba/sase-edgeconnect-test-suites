import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc19_radius_snooping_delete_entry
]
class TestTC19RadiusSnoopingDeleteEntry(SystemVxoaRadiusSnoopingFeatureTemp, TestCase):
    """
    VXOA-73492: Verify tunbug gu3 command output and learnt entries get deleted on graceful logout.
    author: rbaranwal
    Test Steps:
        1. Assuming Clearpass is configured with Users, Roles, Enforcement Profiles and Policies.
        2. Assuming Access Point is pre configured.
        3. Connect windows VM1 to AP-wifi with 802.1x authentication.
        4. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        5. Verify the output of tunbug gu3 output.
        6. Gracefully logout windows VM1 from connected wifi, send accounting stop message.
        7. Verify the snooped radius attributes on appliance with tunbug gu4 command.
        7. Verify that learnt entry is marked for deletion in tunbug gu4 output.
        8. Wait for 630 seconds, verify that entry is removed now.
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

    def test_tc19_radius_snooping_delete_entry(self):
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

        # Verify tunbug \n g \n u \n 3 command output
        spsess = self.spsession[self.appliances[0]]

        try:
            cmd = "tunbug"
            output = spsess.sendline(cmd)
            time.sleep(5)
            spsess.sendline('g')
            time.sleep(5)
            spsess.sendline('u')
            time.sleep(5)
            spsess.sendline('3')
            spsess.PROMPT = "Valid Client Ip address:"
            spsess.prompt()
            spsess.sendline(src_ip)
            spsess.PROMPT = "Enter Segment :"
            spsess.prompt()
            spsess.sendline("Default") # Enter Segment
            spsess.PROMPT = "q: Quit"
            spsess.prompt()
            output = spsess.before
            spsess.sendline('q')
            time.sleep(5)
            spsess.sendline('q')
            spsess.PROMPT = r"%s \(config\) \# " % spsess.hostname
            spsess.prompt(10)
            exp_vals = {"User Profile for IP :%s" % src_ip,
                        "mac : 90de80db24ed",
                        "role : auto_engineering",
                        "user : newuser ",
                        "os : Win 10",
                        "group : 100",
                        "vlan : 27"
                        }
            for val in exp_vals:
                assert_true(val in output, "Error: Did not find expected values %s" % val)
        except Exception as e:
            spsess.PROMPT = r"%s \(config\) \# " % spsess.hostname
            spsess.prompt(10)


        # Gracefully logout, send accounting stop message.
        self.disconnect_wlan_on_windowsVM(self.windows_sess[0])
        time.sleep(30)

        # Verify that entry is marked for deletion.
        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        self.verify_user_details_in_cache(learned_cache,
                                          exp_vals={"User Name": self.user1['name'], "User Role": self.user1['role'],
                                                    "User MAC": self.user1['mac'], "User Group": self.user1['group'],
                                                    "User Vlan": self.user1['vlan'],
                                                    "User Device": self.user1['device'],
                                                    "VRF": "Default", "User IP": src_ip,
                                                    "State": "Marked for delete"})

        t = 0
        wait_time = 30
        total_time = 630
        while t < total_time:
            cmd = "tunbug gu4"
            output = self.spsession[self.appliances[0]].execute(cmd)
            if self.user1['name'] in output:
                t += wait_time
                self.step.genInfo("The entry is still not removed."
                                  "\nGoing to sleep for %ssecs (%s/%s)" % (wait_time, str(t // wait_time), str(total_time//wait_time)))
                time.sleep(wait_time)
                continue
            break

        learned_cache = self.parse_radius_learned_cache(self.spsession[self.appliances[0]])
        self.verify_user_details_in_cache(learned_cache, exp_vals={})


