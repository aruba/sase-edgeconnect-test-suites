import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_02_vrf_static_route_advertise_to_bgp
]
class Test02VrfStaticRouteAdvertiseToBGP(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure static route in vrf "Default" & "Red"; Advertise static route in vrf "Default" to local BGP peer
    in same vrf, and do not advertise static route in vrf "Red" to bgp peer in vrf "Red"; Verify functionality.
    VXOA-56417	Testcase to verify static route advertisement to bgp
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.sp1_asn = 100
        self.vr_asn = 100
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_02_vrf_static_route_advertise_to_bgp(self):
        # Create route maps to associate with different segments
        self.step.genStep("Create/update subnet share maps to associate with different segments")
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="deny")

        # Enable SubnetSharing per vrf
        self.step.genStep("Associate subnet share maps to vrfs %s and %s" % (self.default_vrf, self.red_vrf))
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red)

        # Create static route in vrfs Default & Red
        self.step.genStep("Create static route in vrfs %s and %s" % (self.default_vrf, self.red_vrf))
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)

        # Configure static routes on VRs to reach loopback ip of appliance
        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'exit']
        cmd_list2 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'exit']
        self.disable_vr_paging(self.vrs[0]['vr_sess'])
        self.disable_vr_paging(self.vrs[1]['vr_sess'])
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)

        # Configure static route on appliance to reach loopback ip of VRs
        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)

        # Configure bgp on VRs and on appliance
        self.step.genStep("Configure bgp on Default and Red vrf interface connected VRs %s & %s respectively"
                          % (self.sp1_default_vrf_vr, self.sp1_red_vrf_vr))
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.vr_lbk_ips[0][0], neighbor=self.sp1_lo0_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface="lo0")
        self.config_bgp_on_vr(self.vrs[1]['vr_sess'], rtr_id=self.vr_lbk_ips[0][1], neighbor=self.sp1_lo1_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, from_interface="lo0")

        # Create/update bgp inbound/outbound route maps
        self.step.genStep("Create/update bgp inbound/outbound route maps on appliance %s" % self.sp1['name'])
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="local", action="deny")

        self.step.genStep("Configure bgp on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[0]))
        default_vrf_bgp_config = {'rtr_id': self.sp1_lo0_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_config)
        self.step.genStep("Configure bgp on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        red_vrf_bgp_config = {'rtr_id': self.sp1_lo1_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[1], **red_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[0]))
        default_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][0], 'lcl_interface': 'lo0', 'remote_as': self.vr_asn,
                                      'rtmap_inbound': self.default_bgp_rtmap_in, 'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_nbr_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        red_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][1], 'lcl_interface': 'lo1', 'remote_as': self.vr_asn,
                                  'rtmap_inbound': self.red_bgp_rtmap_in, 'rtmap_outbound': self.red_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[1], **red_vrf_bgp_nbr_config)

        time.sleep(30)

        # Verify bgp neighbor status
        self.step.genStep("Verify bgp neighbor status")
        for nbr_ip, vrf in zip([self.vr_lbk_ips[0][0], self.vr_lbk_ips[0][1]], [self.default_vrf, self.red_vrf]):
            assert_true(self.ValidateBGPStatus(nbr_ip, appliance=self.spsessions[0], vrf_name=vrf, retry=20))
        
        # Verify routes on VR
        subnet = self.static_route_prefix.split("/")[0]
        self.step.genStep("Verify static route is advertised in vrf %s to %s" % (self.vrfs[0], self.sp1_default_vrf_vr))
        subnet_found = self.verify_subnet_on_vr(self.vrs[0]['vr_sess'], subnet=subnet, table="bgp")
        assert_true(subnet_found, "Static route not found on %s" % self.sp1_default_vrf_vr)

        self.step.genStep("Verify static route is not advertised in vrf %s to %s" % (self.vrfs[1], self.sp1_red_vrf_vr))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=subnet, iterations=5, table="bgp")
        assert_false(subnet_found, "Static route unexpectedly found on %s" % self.sp1_red_vrf_vr)

        self.step.genStep("Now, allow static router advertisement in vrf %s for bgp" % self.red_vrf)
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="local",
                                    action="permit")
        time.sleep(30)
        self.step.genStep("Verify static route is now advertised in vrf %s to %s" % (self.vrfs[1], self.sp1_red_vrf_vr))
        subnet_found = self.verify_subnet_on_vr(self.vrs[1]['vr_sess'], subnet=subnet, iterations=5, table="bgp")
        assert_true(subnet_found, "Static route not found on %s" % self.sp1_red_vrf_vr)

    def tearDown(self):
        self.step.genStep("Unconfigure BGP on VRs %s" % self.sp1['vr_names'])
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.unconfig_bgp_on_vr(self.vrs[1]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrfs %s" % (self.sp1['name'], self.vrfs))
        for vrf in self.vrfs:
            self.unconfig_bgp_on_sp(self.sp1, vrfname=vrf)
        self.step.genStep("Delete static routes in vrfs %s and %s" % (self.default_vrf, self.red_vrf))
        for vrf in self.vrfs:
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove/reset subnet share maps and bgp route maps")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.default_bgp_rtmap_in, map_type="bgp-inbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.default_bgp_rtmap_out, map_type="bgp-outbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.red_bgp_rtmap_in, map_type="bgp-inbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.red_bgp_rtmap_out, map_type="bgp-outbound")
