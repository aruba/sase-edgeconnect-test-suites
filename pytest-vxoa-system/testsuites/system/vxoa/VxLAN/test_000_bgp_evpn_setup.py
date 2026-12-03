import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import clearpass_helper
import os
import sys

pytestmark = [
    pytest.mark.BGP_EVPN,
    pytest.mark.test_00_bgp_evpn_setup,
    pytest.mark.test_multi,
    pytest.mark.test_mini
]
class Test00BGPEVPNSetup(SystemVxoaBGPEVPN, TestCase):
    """
    configure evpn-bgp peer (vni, route-targets); ensure the evpn peer comes up fine & no errors in the log.
    VXOA-XXXX	Testcase to configure bgp evpn
    steps:
    1. Cleanup Overlay, and configure ACL and create Overlay
    2. Initialize Segements
    3. Remove stale entries like unconfigure BGP, VxLAN, Roles, Interface config
    4. Configure loopback orchestration
    5. Configure Role mapping in GMS

    author: <redacted>
    """

    def test_00_BGP_EVPN_Setup(self):
        self.init()
        self.cleanup_overlays()
        self.configACL()
        self.createOverlay()
        self.step.genStep("Configuration on SP")
        self.enable_auto_subnet_sharing(self.spsessions)
        self.vrf_init()
        self.enable_vrf()
        self.add_segments(self.all_segments)
        self.enableSubnetSharing_vrf(sps=self.sps)
        self.delete_zones()

        self.step.genStep("unconfig BGP")

        # Combine all switch configurations into a list of tuples
        switches = [
            (self.sw0_vrf, self.zone_name, self.spsessions[0], self.sw_sessions[0], self.sw0_vlan_intf, self.sw0_vlan,
             self.sw0_vlan_intf_ip, self.sw_asn[0], self.roles, self.gpId),
            (self.sw1_vrf, self.zone_name, self.spsessions[1], self.sw_sessions[1], self.sw1_vlan_intf, self.sw1_vlan,
             self.sw1_vlan_intf_ip, self.sw_asn[1],self.roles, self.gpId),
            (self.sw2_vrf, self.zone_name, self.spsessions[2], self.sw_sessions[2], self.sw2_vlan_intf, self.sw2_vlan,
             self.sw2_vlan_intf_ip, self.sw_asn[2],self.roles, self.gpId),
            (self.sw3_vrf, self.zone_name, self.spsessions[3], self.sw_sessions[3], self.sw3_vlan_intf, self.sw3_vlan,
             self.sw3_vlan_intf_ip, self.sw_asn[3], self.roles, self.gpId)
        ]

        # Loop over the configurations
        for i, (vrf_list, zone, spsession, sw_session, vlan_intf_list, vlan_list, vlan_intf_ip, asn, roles, gpId) in enumerate(switches):
            for vrf, vlan_intf, vlan, intf_ip in zip(vrf_list, vlan_intf_list, vlan_list, vlan_intf_ip):
                self.vrfId, self.zoneId = self.get_seg_zone_id(vrf, zone)
                self.unconfig_bgp(spsession, self.vrfId)
                self.unconfig_interface(sw_session, vlan_intf, vlan, intf_ip, asn, vrf)
            for role,gp_id in zip(roles, gpId):
                self.clear_Roles_on_Switch(session=sw_session, role=role)
                self.config_Roles_on_Switch(session=sw_session, role=role, gpId=gp_id)

        self.configRolesOnSP(clearRoles=True)
        self.configRolesOnSP(createRoles=True)
        self.config_loopback_orch(self.loopback_pool_subnet)
        #self.config_cppm_services()


    def tearDown(self):
        self.step.genStep("unconfig BGP")
        self.clearAllVRInfo(self.sws)
        #self.cppm_delete_service_by_name(self.clearpass_service_name)

