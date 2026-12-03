import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_auth_mini_reg,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc65_nac_dot1x_preempt_mac_auth_port_movement
]
class TestTC65NACDot1xPreemptMACAuthPortMovement(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-xxxxx: Verify the dot1x authentication preempts mac authentication on port movement.

        Test Steps:
            1. Add sub interface on appliance lan interface
            2. Configure aaa profile with both mac and dot1x profiles.
            3. Configure dot1x auth for both lan interface and lan sub interface
            4. Start wpa client on TG for vlan interface
            5. Verify nac station is authenticated on lan sub interface
            6. Start wpa client on TG for eth1 interface.
            7. Verify nac station is authenticated on lan interface lan0.
            8. Flap lan0 interface to clear the authenticated stations
            9. Configure mac auth for lan interface and dot1x auth for lan sub interface
            10. Start wpa client on TG for vlan interface
            11. Start ping from TG to lan sub interface.
            11. Verify nac station is authenticated on lan interface lan0
            12. Abort ping from TG.
            13. Start ping from TG to lan interface lan0
            14. Verify the station is still authenticated with dot1x auth and not mac auth as dot1x has precedence over mac auth.
            15. Stop wpa client on TG.
            16. Abort ping traffic.
            17. Configure mac auth for both lan interface and lan sub interface.
            18. Send ping traffic from TG vlan interface.
            19. Verify nac station is authenticated with mac auth on lan sub interface
            20. Start ping traffic from TG to appliance lan interface.
            21. Verify nac station is authenticated with mac auth on lan interface lan0


        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
        """

    def init(self):
        pass

    def test_tc65_nac_dot1x_preempt_mac_auth_port_movement(self):
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip,
                               vlan=self.sub_int_1_vlan, wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int,
                               self.tg_vlan_int_1_ip, self.tg_vlan_int_1_gw, dst_net=self.tg_vlan_int_1_route)
        self.enable_nac(self.sp1)
        self.add_dot1x_profile(self.sp1, name="dot1x_prof")
        self.add_nac_server(self.sp1, server_name="srv1", server_ip_addr=(lab_credentials.get('ip_0967')), secret_key="Testing123",
                            interface="wan0")
        self.add_nac_server_group(self.sp1, "srv_grp1", ["srv1"])
        self.add_aaa_profile(self.sp1, name="aaa_prof", mac_server_group="srv_grp1",
                             dot1x_profile="dot1x_prof", dot1x_server_group="srv_grp1")
        self.apply_nac_policies(self.sp1, self.sub_int_1_subint, "aaa_prof", "dot1x")
        self.apply_nac_policies(self.sp1, self.sub_int_1_int, "aaa_prof", "dot1x")
        self.wpa_dot1x_auth_request(self.tg_client1, intf="eth1.27")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="802.1x", interface=self.sub_int_1_subint)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.wpa_dot1x_auth_request(self.tg_client1, intf="eth1")
        self.sendPingTraffic(self.tg_client1, (lab_credentials.get('ip_0957')))
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="802.1x", interface=self.sub_int_1_int)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)



        self.abortPingTraffic(self.tg_client1)

        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)

        self.enable_nac(self.sp1)
        self.add_dot1x_profile(self.sp1, name="dot1x_prof")
        self.add_nac_server(self.sp1, server_name="srv1", server_ip_addr=(lab_credentials.get('ip_0967')), secret_key="Testing123",
                            interface="wan0")
        self.add_nac_server_group(self.sp1, "srv_grp1", ["srv1"])
        self.add_aaa_profile(self.sp1, name="aaa_prof", mac_server_group="srv_grp1",
                             dot1x_profile="dot1x_prof", dot1x_server_group="srv_grp1")
        self.apply_nac_policies(self.sp1, self.sub_int_1_subint, "aaa_prof", "dot1x")
        self.apply_nac_policies(self.sp1, self.sub_int_1_int, "aaa_prof", "mac")
        self.wpa_dot1x_auth_request(self.tg_client1, intf="eth1.27")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="802.1x", interface=self.sub_int_1_subint)

                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)

        self.abortPingTraffic(self.tg_client1)
        self.sendPingTraffic(self.tg_client1, (lab_credentials.get('ip_0957')))
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="802.1x", interface=self.sub_int_1_subint)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)



        self.abortPingTraffic(self.tg_client1)

        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)

        self.enable_nac(self.sp1)
        self.add_mac_auth_profile(self.sp1, name="mac_auth_prof")
        self.add_nac_server(self.sp1, server_name="srv1", server_ip_addr=(lab_credentials.get('ip_0967')), secret_key="Testing123",
                            interface="wan0")
        self.add_nac_server_group(self.sp1, "srv_grp1", ["srv1"])
        self.add_aaa_profile(self.sp1, name="aaa_prof", mac_profile="mac_auth_prof", mac_server_group="srv_grp1",
                             dot1x_server_group="srv_grp1")
        self.apply_nac_policies(self.sp1, self.sub_int_1_subint, "aaa_prof", "mac")
        self.apply_nac_policies(self.sp1, self.sub_int_1_int, "aaa_prof", "mac")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="MAC", interface=self.sub_int_1_subint)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)


        self.abortPingTraffic(self.tg_client1)
        time.sleep(10)
        self.sendPingTraffic(self.tg_client1, (lab_credentials.get('ip_0957')))
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="MAC", interface=self.sub_int_1_int)
                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)

        self.abortPingTraffic(self.tg_client1)

        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.remove_nac_config(self.sp1)

        self.enable_nac(self.sp1)
        self.add_mac_auth_profile(self.sp1, name="mac_auth_prof")
        self.add_dot1x_profile(self.sp1, name="dot1x_prof")
        self.add_nac_server(self.sp1, server_name="srv1", server_ip_addr=(lab_credentials.get('ip_0967')), secret_key="Testing123",
                            interface="wan0")
        self.add_nac_server_group(self.sp1, "srv_grp1", ["srv1"])
        self.add_aaa_profile(self.sp1, name="aaa_prof", mac_profile="mac_auth_prof", mac_server_group="srv_grp1",
                             dot1x_profile="dot1x_prof", dot1x_server_group="srv_grp1")
        self.apply_nac_policies(self.sp1, self.sub_int_1_subint, "aaa_prof", "mac")
        self.apply_nac_policies(self.sp1, self.sub_int_1_int, "aaa_prof", "dot1x")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="MAC", interface=self.sub_int_1_subint)

                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)

        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_request(self.tg_client1, intf="eth1")
        self.sendPingTraffic(self.tg_client1, (lab_credentials.get('ip_0957')))
        time.sleep(60)
        for i in range(5):
            try:
                self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                              eap_state="SUCCESS2 (AUTHORIZED)",
                                              auth_type="802.1x", interface=self.sub_int_1_int)

                break
            except AssertionError as e:
                if i == 4:
                    self.step.genInfo("Error: Verification not successful after 300secs")
                    raise
                self.step.genInfo("Verification not successful, will verify again after 60 secs.")
                time.sleep(60)


    def tearDown(self):
        self.remove_nac_config(self.sp1)
        self.abortPingTraffic(self.tg_client1)
        self.wpa_dot1x_auth_stop(self.tg_client1)
        self.del_sub_interface(self.sp1, self.sub_int_1_int, self.sub_int_1_ip, vlan=self.sub_int_1_vlan)
        self.remove_interface_from_nac_config(self.sp1, self.sub_int_1_subint)
        self.removeVlanOnTG(self.tg_client1, self.tg_vlan_int_1_vlan, self.tg_vlan_int_1_int, self.tg_vlan_int_1_ip)
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])