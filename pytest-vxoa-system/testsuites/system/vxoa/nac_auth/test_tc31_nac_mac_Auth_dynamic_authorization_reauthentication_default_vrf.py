import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc31_nac_mac_Auth_dynamic_authorization_reauthentication_default_vrf
]
class TestTC31NACMacAuthDynamicAuthorizationReAuthenticationDefaultVRF(SystemVxoaNACAuthTemp, TestCase):
    """
        VXOA-79539: DA - mac: Verify session reautentication using dynamic autherisation with segmenation enabled

        author: rbaranwal
        Test Steps:
            1. Enable Segmentation
            2. Configure MAC Auth on appliance lan interface
            3. Send ping traffic to remote TG/Clearpass
            4. Verify nac station is authenticated
            5. Verify flows on orch.
            6. Get connected time for authenticated station.
            7. Configure dynamic authorization server.
            8. Trigger Dynamic Authorization from clearpass server
            9. Verify that station is still authenticated
            10. Verify connected time is same as previous value.
            11. Configure dynamic authorization in mac auth profile.
            12. Trigger Dynamic Authorization disconnect from clearpass server
            13. Verify station is authenticated and connected time is not same.
        Topology:

        Supported VXOA version: 9.5.4+
        Feature: NAC Authentication
        Keyword: NAC Authentication
        Category/Group: NAC Authentication
    """

    def init(self):
        pass

    def test_tc31_nac_mac_Auth_dynamic_authorization_reauthentication_default_vrf(self):
        self.vrf_init()
        self.enable_vrf()
        self.add_segments()
        self.configure_mac_auth(self.sp1)
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.abortPingTraffic(self.tg_client1)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")
        connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        self.step.genStep("Adding Dynamic authorization server")
        self.add_nac_server(self.sp1, server_name="srv_da", server_ip_addr=(lab_credentials.get('ip_0967')),
                            port="3799", secret_key="Testing123", interface="wan0")
        # self.abortPingTraffic(self.tg_client1)
        time.sleep(60)
        self.trigger_dynamic_authorization(mac_addr=self.mac_addresses[0], da_enf_profile="Ecorg-COA-Session-Reauthenticate")
        time.sleep(120)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)", auth_type="MAC")
        new_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        assert_true(connected_time == new_connected_time,
                    "Error: With dynamic authorization not configured to aaa_profile, "
                    "the session is getting re-authenticated with dynamic authorization disconnect")
        self.configure_dynamic_authorization(self.sp1, da_server="srv_da", aaa_prof="aaa_prof")
        self.trigger_dynamic_authorization(mac_addr=self.mac_addresses[0], da_enf_profile="Ecorg-COA-Session-Reauthenticate")
        time.sleep(120)
        # Verify that nac station is disconnected and no entry present in output.
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (RE-AUTHORIZED)", auth_type="MAC")
        final_connected_time = self.get_nac_station_by_mac(self.sp1, self.mac_addresses[0])['Connected time']
        assert_true(final_connected_time != new_connected_time, "Error: the session did not go for reauthentication")

    def tearDown(self):
        self.delete_segments()
        self.disable_vrf()
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

