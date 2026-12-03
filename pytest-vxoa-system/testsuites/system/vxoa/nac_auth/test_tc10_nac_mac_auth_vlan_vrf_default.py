import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.nac_auth,
    pytest.mark.nac_mac_auth,
    pytest.mark.test_tc10_nac_mac_auth_vlan_vrf_default
]
class TestTC10NACMacAuthVlanVrfDefault(SystemVxoaNACAuthTemp, TestCase):

    def init(self):
        pass

    def test_tc10_nac_mac_auth_vlan_vrf_default(self):
        # 1. Configure nac profiles on appliance
        # 2. Start ping traffic from TG
        # 3. Verify nac station is authenticated
        # 4. Verify ping flow
        # 5. Verify Radius flow at port 1812
        # 6. shut no shut interface
        self.vrf_init()
        self.enable_vrf()
        self.step.genInfo("wait for 3 minutes for tunnels to come up")
        time.sleep(180)
        self.step.genStep("Adding sub-interface to lan interface of appliance")
        self.add_sub_interface(self.sp1, 'lan0', (lab_credentials.get('ip_1004')),
                               vlan='27', wanNexthop=None, lanSide=True)
        self.configureVlanOnTG(self.tg_client1, '27', 'eth1', (lab_credentials.get('ip_1005')), (lab_credentials.get('ip_1004')), dst_net=(lab_credentials.get('ip_0942') + "/16"))
        self.configure_mac_auth(self.sp1, apply_interface="lan0.27")
        self.sendPingTraffic(self.tg_client1, self.remote_dst_ip)
        time.sleep(90)
        self.verify_nac_station_state(self.sp1, self.mac_addresses[0], pae_state="AUTHENTICATED",
                                      eap_state="SUCCESS2 (AUTHORIZED)",
                                      auth_type="MAC")
        self.verify_self_destined_traffic_authenticated(self.tg_client1, self.sp1, lan_interface=self.sub_int_1_subint,
                                                        src_ip=self.tg_vlan_int_1_ip, dst_ip=self.sub_int_1_ip)
        self.verify_self_generated_traffic_authenticated(self.sp1, self.tg_client1, lan_interface=self.sub_int_1_subint,
                                                         src_ip=self.sub_int_1_ip, dst_ip=self.tg_vlan_int_1_ip)
    def tearDown(self):
        self.abortPingTraffic(self.tg_client1)
        self.remove_nac_config(self.sp1)
        self.del_sub_interface(self.sp1, 'lan0', (lab_credentials.get('ip_1004')), vlan='27')
        self.remove_interface_from_nac_config(self.sp1, 'lan0.27')
        self.removeVlanOnTG(self.tg_client1, '27', 'eth1', (lab_credentials.get('ip_1005')))
        self.tg_client1['tgsess'].execute("route add -net %s gw %s" %
                                          (self.tg_route_subnet_gws[0], self.tg_route_subnet_gws[1]))
        self.delete_segments()
        self.disable_vrf()
        self.clear_nac_stations(self.sp1, self.nac_interfaces[0])

