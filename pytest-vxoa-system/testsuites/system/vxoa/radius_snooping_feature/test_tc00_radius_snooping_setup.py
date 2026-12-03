import lab_credentials
import pytest
import os

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import clearpass_helper

pytestmark = [
    pytest.mark.radius_snooping,
    pytest.mark.test_tc00_radius_snooping_setup
]
class TestTC00RadiusSnoopingSetup(SystemVxoaRadiusSnoopingFeatureTemp, SystemVxoaVRFTemp, TestCase):
    """
    VXOA-73473: Setup script to configure pre-requisites for radius snooping feature testcases.
    author: rbaranwal
    Test Steps:
        1. Configure Roles on Orchestrator.
        2. Configure Overlay 'Default' with Overlay ACL "match everything".
        3. Apply BIO to appliances.
        4. Add route for dest TG server on appliance.
        5. Configure dhcp server on lan interface of appliance.
        6. Configure sub-interfaces on lan interface of appliance.
        7. Configure dhcp server on sub-interfaces created.
    Topology:
        Win VM1[client] --------- Access Point ------ ECVA---------wanem----------ECVC------Switch -------TGC1[Server]
                                  /                                                  \
                                /                                                     \
                Win VM2[client]                                                     ClearPass Server
    Supported VXOA version: 9.4.2+
    Feature:                Radius Snooping
    Keyword:                Radius Snooping
    Category/Group:         radius_snooping
    """
    def init(self):
        pass

    def test_tc00_radius_snooping_setup(self):
        self.cppm = clearpass_helper.Clearpass(self.clearpass_host, self.clearpass_client_id,
                                               self.clearpass_client_secret, self.clearpass_username,
                                               self.clearpass_password)
        file_path = os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/"
        self.cppm.cppm_parse_file_add_enf_profile(file_path + "/" + self.clearpass_enf_pro_file, "RADIUS")
        self.cppm.cppm_parse_file_add_enf_profile(file_path + "/" + self.clearpass_enf_pro_2_file, "RADIUS")
        self.cppm.cppm_parse_file_add_enf_policy(file_path + "/" + self.clearpass_enf_pol_file)
        self.cppm.cppm_parse_file_add_service(file_path + "/" + self.clearpass_service_file,
                                              "802.1X Wireless", position=7)

        self.step.genStep("Add Roles to Orchestrator")
        role_data = {"0": {"role_str": "default", "gpid": 0,"id": "0"},
                     "1": {"role_str": "unknown","gpid": 65535,"id": "1"},
                     "2": {"role_str": self.user1['role'], "gpid": self.user1['group'], "id": "2"},
                     "3": {"role_str": self.user2['role'], "gpid": self.user2['group'], "id": "3"}
                     }
        postGmsRestSession(GmsRestURL.ROLES, role_data)
        self.step.genStep("Add BIO to Orchestrator")
        BIOdetail = {'name': "Default",
                       'wanPorts': {"primary": ['1'], "backup":[]},
                       'boostTraffic': True,
                       'zoneId': 0,
                       'overlayFallbackOption': '1',
                       'internetPolicy': {"policyList": ["backhaul_via_overlay"], "localBreakout": {}},
                       'match': {"overlayAcl": "{\"data\":{\"Overlay_Default\":{\"entry\":{\"1010\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        self.createBIO(BIOdetail=BIOdetail)
        self.step.genStep("Applying BIO to Appliances")
        self.applyBIO(BIO="Default", sps=[self.sps[0], self.sps[2]])
        self.step.genStep("Add dest server route on Appliance")
        self.add_route_vrf(sps=[self.sps[2]], prefix=(lab_credentials.get('ip_1162') + "/24"), nexthop=(lab_credentials.get('ip_0966')), interface="lan0", metric=50,
                           dir="ANY")
        self.step.genStep("Configure DHCP server on lan interface")
        self.configure_dhcp_server(self.sps[0], self.dhcp_interfaces[0], appliance_ip=self.dhcp_appliance_ips[0],
                                   subnet=self.dhcp_subnets[0], start_ip_range=self.dhcp_start_ip_ranges[0],
                                   end_ip_range=self.dhcp_end_ip_ranges[0], gateway_ip=self.dhcp_gateway_ips[0],
                                   static_ip_assignment={"host": self.dhcp_static_conf[0],
                                                         "mac": self.dhcp_static_conf[1],
                                                         "ip": self.dhcp_static_conf[2]})
        self.step.genStep("Adding sub-interface - 1 to lan interface of appliance")
        self.add_sub_interface(self.sps[0], self.subint_interfaces[0], self.subint_ips[0],
                               vlan=self.subint_vlans[0], wanNexthop=None, lanSide=True)

        self.step.genStep("Configuring DHCP server on lan sub interface - 1")
        self.configure_dhcp_server(self.sps[0], self.dhcp_interfaces[1], appliance_ip=self.dhcp_appliance_ips[1],
                                   subnet=self.dhcp_subnets[1], start_ip_range=self.dhcp_start_ip_ranges[1],
                                   end_ip_range=self.dhcp_end_ip_ranges[1], gateway_ip=self.dhcp_gateway_ips[1])

        self.step.genStep("Adding sub-interface - 2 to lan interface of appliance")
        self.add_sub_interface(self.sps[0], self.subint_interfaces[1], self.subint_ips[1],
                               vlan=self.subint_vlans[1], wanNexthop=None, lanSide=True)

        self.step.genStep("Configuring DHCP server on lan sub interfaces - 2")
        self.configure_dhcp_server(self.sps[0], self.dhcp_interfaces[2], appliance_ip=self.dhcp_appliance_ips[2],
                                   subnet=self.dhcp_subnets[2], start_ip_range=self.dhcp_start_ip_ranges[2],
                                   end_ip_range=self.dhcp_end_ip_ranges[2], gateway_ip=self.dhcp_gateway_ips[2])

    def tearDown(self):
        self.step.genStep("skipped teardown for setup file.")


