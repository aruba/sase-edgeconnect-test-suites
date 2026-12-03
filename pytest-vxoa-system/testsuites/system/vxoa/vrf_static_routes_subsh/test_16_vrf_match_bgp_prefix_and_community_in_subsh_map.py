import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_16_vrf_match_bgp_prefix_and_community_in_subsh_map
]
class Test16VrfMatchBGPPrefixAndCommunityInSubshMap(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure three VRFs (Default, Red, Blue); Associate different route-map with each vrf.
    Allow specific bgp route that matches specific community to be subnet shared and deny others.
    VXOA-56431	Testcase to verify matching bgp prefix and community inside subnet share map
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]
        self.zones = ["Default", "Default", "Default"]
        self.vr_asn = 100
        self.sp1_asn = 100
        self.bgp_comm = {self.default_vrf: "100:200", self.red_vrf: "100:300", self.blue_vrf: "100:400"}
        self.static_route_config_default_vr = ['conf t', 'ip route %s %s %s' % (self.sp1_lo0_ip, self.mask_32bit, self.sp1_intf_to_default_vrf_vr_ip), 'exit']
        self.static_route_config_red_vr = ['conf t', 'ip route %s %s %s' % (self.sp1_lo1_ip, self.mask_32bit, self.sp1_intf_to_red_vrf_vr_ip), 'exit']
        self.static_route_config_blue_vr = ['conf t', 'ip route %s %s %s' % (self.sp1_lo2_ip, self.mask_32bit, self.sp1_intf_to_blue_vrf_vr_ip), 'exit']
        self.static_route_unconfig_default_vr = ['conf t', 'no ip route %s %s %s' % (self.sp1_lo0_ip, self.mask_32bit, self.sp1_intf_to_default_vrf_vr_ip), 'exit']
        self.static_route_unconfig_red_vr = ['conf t', 'no ip route %s %s %s' % (self.sp1_lo1_ip, self.mask_32bit, self.sp1_intf_to_red_vrf_vr_ip), 'exit']
        self.static_route_unconfig_blue_vr = ['conf t', 'no ip route %s %s %s' % (self.sp1_lo2_ip, self.mask_32bit, self.sp1_intf_to_blue_vrf_vr_ip), 'exit']
        self.rtmap_default_vr = ['conf t', 'route-map rtmap1 permit 10', 'match route-type local', 'set community %s' % self.bgp_comm[self.default_vrf], 'end']
        self.rtmap_red_vr = ['conf t', 'route-map rtmap1 permit 10', 'match route-type local', 'set community %s' % self.bgp_comm[self.red_vrf], 'end']
        self.rtmap_blue_vr = ['conf t', 'route-map rtmap1 permit 10', 'match route-type local', 'set community %s' % self.bgp_comm[self.blue_vrf], 'end']
        self.bgp_config_default_sp = {'rtr_id': self.sp1_lo0_ip, 'asn': self.sp1_asn}
        self.bgp_config_red_sp = {'rtr_id': self.sp1_lo1_ip, 'asn': self.sp1_asn}
        self.bgp_config_blue_sp = {'rtr_id': self.sp1_lo2_ip, 'asn': self.sp1_asn}
        self.bgp_nbr_config_default_sp = {'n_ip': self.vr_lbk_ips[0][0], 'lcl_interface': 'lo0', 'remote_as': self.vr_asn,
                                   'rtmap_inbound': self.default_bgp_rtmap_in,
                                   'rtmap_outbound': self.default_bgp_rtmap_out}
        self.bgp_nbr_config_red_sp = {'n_ip': self.vr_lbk_ips[0][1], 'lcl_interface': 'lo1', 'remote_as': self.vr_asn,
                                   'rtmap_inbound': self.red_bgp_rtmap_in,
                                   'rtmap_outbound': self.red_bgp_rtmap_out}
        self.bgp_nbr_config_blue_sp = {'n_ip': self.vr_lbk_ips[0][2], 'lcl_interface': 'lo2', 'remote_as': self.vr_asn,
                                   'rtmap_inbound': self.blue_bgp_rtmap_in,
                                   'rtmap_outbound': self.blue_bgp_rtmap_out}
        self.subnet_list = {self.default_vrf: [self.vr_lbk_ips[1][0] + "/" + self.prefixlength_32bit],
                       self.red_vrf: [self.vr_lbk_ips[1][1] + "/" + self.prefixlength_32bit],
                       self.blue_vrf: [self.vr_lbk_ips[1][2] + "/" + self.prefixlength_32bit]}
        self.not_to_be_found_subnet_list = {self.default_vrf: [self.vr_lbk_ips[2][0] + "/" + self.prefixlength_32bit],
                       self.red_vrf: [self.vr_lbk_ips[2][1] + "/" + self.prefixlength_32bit],
                       self.blue_vrf: [self.vr_lbk_ips[2][2] + "/" + self.prefixlength_32bit]}

    def test_16_vrf_match_bgp_prefix_and_community_in_subsh_map(self):
        #self.update_deployment_profile_vrf(self.sp1, all_update=False, interfaces=self.interfaces, vrfs=self.vrfs, zone_update=True, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_config_default_vr)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=self.static_route_config_red_vr)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=self.static_route_config_blue_vr)

        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)

        self.step.genStep("Create redistribution map to associate with different segments. Match on both BGP community & prefix.")
        metric = 80
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio=10, src_proto='bgp',
                                    match_prefix=self.vr_lbk_ips[1][0]+"/32", match_comm_flt=self.bgp_comm[self.default_vrf],
                                    action='permit', set_metric=metric)
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio=10, src_proto='bgp',
                                    match_prefix=self.vr_lbk_ips[1][1]+"/32", match_comm_flt=self.bgp_comm[self.red_vrf],
                                    action='permit', set_metric=metric)
        self.add_redistribution_map(self.sp1, self.rtmap_blue, map_type="subshare-out", prio=10, src_proto='bgp',
                                    match_prefix=self.vr_lbk_ips[1][2]+"/32", match_comm_flt=self.bgp_comm[self.blue_vrf],
                                    action='permit', set_metric=metric)
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")

        self.step.genStep("Enable SubnetSharing per vrf and use respective rtmap for each vrf")
        for i in range(3):
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.vrfs[i], rtmap_to_subsh=self.redistmaps[i])

        self.step.genStep("Configure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.rtmap_default_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.vr_lbk_ips[0][0], neighbor=self.sp1_lo0_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][0], self.mask_32bit],
                            [self.vr_lbk_ips[2][0], self.mask_32bit]], send_comm=True, rtmap="rtmap1", rtmap_dir="out")
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.vrfs[0]))
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[0], **self.bgp_config_default_sp)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[0]))
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[0], **self.bgp_nbr_config_default_sp)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_red_vrf_vr)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=self.rtmap_red_vr)
        self.config_bgp_on_vr(self.vrs[1]['vr_sess'], rtr_id=self.vr_lbk_ips[0][1], neighbor=self.sp1_lo1_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][1], self.mask_32bit],
                              [self.vr_lbk_ips[2][1], self.mask_32bit]], send_comm=True, rtmap="rtmap1", rtmap_dir="out")
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.vrfs[1]))
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[1], **self.bgp_config_red_sp)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[1], **self.bgp_nbr_config_red_sp)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_blue_vrf_vr)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=self.rtmap_blue_vr)
        self.config_bgp_on_vr(self.vrs[2]['vr_sess'], rtr_id=self.vr_lbk_ips[0][2], neighbor=self.sp1_lo2_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][2], self.mask_32bit],
                            [self.vr_lbk_ips[2][2], self.mask_32bit]], send_comm=True, rtmap="rtmap1", rtmap_dir="out")
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.vrfs[2]))
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[2], **self.bgp_config_blue_sp)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[2]))
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[2], **self.bgp_nbr_config_blue_sp)

        time.sleep(30)
        # Verify bgp neighbor status
        self.step.genStep("Verify bgp neighbor status")
        nbr_ip_list = [self.vr_lbk_ips[0][0], self.vr_lbk_ips[0][1], self.vr_lbk_ips[0][2]]
        for nbr_ip, vrf in zip(nbr_ip_list, self.vrfs):
            assert_true(self.ValidateBGPStatus(nbr_ip, appliance=self.spsessions[0], vrf_name=vrf, retry=20))
        time.sleep(30)
        # Verify routes for different vrfs on remote peer
        for vrf in self.vrfs:
            self.step.genStep("Verify the bgp routes that should be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            for subnet in self.subnet_list[vrf]:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf, metric=metric, community=self.bgp_comm[vrf])
                assert_true(subnet_found, "Subnet %s not found in vrf %s on remote peer %s" % (subnet, vrf, self.sp2['name']))

        for vrf in self.vrfs:
            self.step.genStep("Verify the routes that should not be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            for subnet in self.not_to_be_found_subnet_list[vrf]:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                assert_false(subnet_found, "Subnet %s found in vrf %s on remote peer %s, this is not expected" % (subnet, vrf, self.sp2['name']))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static routes in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove/reset redistribution maps")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_blue, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.default_bgp_rtmap_in, map_type="bgp-inbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.default_bgp_rtmap_out, map_type="bgp-outbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.red_bgp_rtmap_in, map_type="bgp-inbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.red_bgp_rtmap_out, map_type="bgp-outbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.blue_bgp_rtmap_in, map_type="bgp-inbound")
        self.remove_redistribution_map(self.sp1, rtmap=self.blue_bgp_rtmap_out, map_type="bgp-outbound")
        self.step.genStep("Unconfigure BGP on appliance %s from vrfs %s" % (self.sp1['name'], ", ".join(self.vrfs)))
        for vr_num, vrf in enumerate(self.vrfs):
            self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=vrf, nbr_ip=self.vr_lbk_ips[0][vr_num])
            self.unconfig_bgp_on_sp(self.sp1, vrfname=vrf)
        self.step.genStep("Unconfigure BGP on VRs %s" % ", ".join(self.sp1['vr_names']))
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.unconfig_bgp_on_vr(self.vrs[1]['vr_sess'])
        self.unconfig_bgp_on_vr(self.vrs[2]['vr_sess'])
        self.step.genStep("Delete route-map from VRs %s" % self.sp1['vr_names'])
        cmd_list = ['conf t', 'no route-map rtmap1', 'exit']
        for vr in self.vrs[0:3]:
            self.config_vr(vr['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Delete above created static routes from VRs")
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_unconfig_default_vr)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=self.static_route_unconfig_red_vr)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=self.static_route_unconfig_blue_vr)

