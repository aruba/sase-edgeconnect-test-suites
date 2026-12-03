import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_12_vrf_subsh_different_src_protocol
]
class Test12VrfSubshDifferentSrcProtocol(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure three VRFs (default, red, blue); Create new sub-share route map for each vrf; Allow OSPF routes only for default;
    Allow BGP routes only for Red, and allow local routes only for Blue; Verify functionality. Then, allow local routes
    for vrfs Default and Red and allow bgp routes for vrf Blue. Verify functionality.
    VXOA-56427	Testcase to verify subnet sharing with different source protocol - local/static, bgp, ospf
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]
        self.zones = ["Default", "Default", "Default"]
        self.sp1_asn = 100
        self.vr_asn = 100
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_pr_id = 100
        self.ospf_wildcard_mask24 = '0.0.0.255'
        self.ospf_wildcard_mask32 = '0.0.0.0'
        self.ospf_area_vr = 0
        self.ospf_area_sp = '0.0.0.0'
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': [],
            'networks': [
                [self.default_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask24, self.ospf_area_vr],
                [self.vr_lbk_ips[3][0], self.ospf_wildcard_mask32, self.ospf_area_vr]
            ]
        }
        self.ospf_route_default = self.vr_lbk_ips[3][0] + "/" + self.prefixlength_32bit
        self.bgp_route_default = self.vr_lbk_ips[1][0] + "/" + self.prefixlength_32bit
        self.bgp_route_red = self.vr_lbk_ips[1][1] + "/" + self.prefixlength_32bit
        self.bgp_route_blue = self.vr_lbk_ips[1][2] + "/" + self.prefixlength_32bit

    def test_12_vrf_subsh_different_src_protocol(self):
        self.step.genStep("Create route maps to associate with different segments")
        rtmaps = {self.rtmap_default: [[10, "local", "deny"], [20, "ospf", "permit"], [30, "bgp", "deny"]],
                  self.rtmap_red: [[10, "local", "deny"], [20, "ospf", "deny"], [30, "bgp", "permit"]],
                  self.rtmap_blue: [[10, "local", "permit"], [20, "ospf", "deny"], [30, "bgp", "deny"]]}
        for rtmap in rtmaps:
            for i in range(3):
                prio = rtmaps[rtmap][i][0]
                src_proto = rtmaps[rtmap][i][1]
                action = rtmaps[rtmap][i][2]
                self.add_redistribution_map(self.sp1, rtmap, map_type="subshare-out", prio=prio, src_proto=src_proto,
                                            action=action)

        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.default_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.red_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_in, map_type="bgp-inbound", prio="10", src_proto="bgp", action="permit")
        self.add_redistribution_map(self.sp1, self.blue_bgp_rtmap_out, map_type="bgp-outbound", prio="10", src_proto="bgp", action="permit")

        # Enable SubnetSharing per vrf and use respective rtmap for each vrf
        self.step.genStep("Enable subnet sharing per vrf and use respective rtmap for each vrf")
        for i in range(3):
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.vrfs[i], rtmap_to_subsh=self.redistmaps[i])

        # Create static route in vrfs Default, Red & Blue
        self.step.genStep("Create static route in vrfs %s, %s & %s" % (self.default_vrf, self.red_vrf, self.blue_vrf))
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)

        # Configure static routes on VRs to reach loopback ip of appliance
        self.step.genStep("Configure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        cmd_list2 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'end']
        cmd_list3 = ['conf t', 'ip route %s 255.255.255.255 %s' % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)

        # Configure static route on appliance to reach loopback ip of VRs
        self.step.genStep("Configure static route on appliance to reach loopback ip of VRs")
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0]+"/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][1]+"/32",
                                 nhop=self.red_vrf_vr_intf_to_sp1_ip, vrf=self.red_vrf)
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][2]+"/32",
                                 nhop=self.blue_vrf_vr_intf_to_sp1_ip, vrf=self.blue_vrf)

        # Configure BGP in each vrf
        self.step.genStep("Configure bgp on VR %s" % self.sp1_default_vrf_vr)
        self.config_bgp_on_vr(self.vrs[0]['vr_sess'], rtr_id=self.vr_lbk_ips[0][0], neighbor=self.sp1_lo0_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][0], self.mask_32bit]])
        self.step.genStep("Configure bgp on appliance %s in vrf %s" % (self.sp1['name'], self.vrfs[0]))
        default_vrf_bgp_config = {'rtr_id': self.sp1_lo0_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[0]))
        default_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][0], 'lcl_interface': 'lo0', 'remote_as': self.vr_asn,
                                      'rtmap_inbound': self.default_bgp_rtmap_in,
                                      'rtmap_outbound': self.default_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[0], **default_vrf_bgp_nbr_config)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_red_vrf_vr)
        self.config_bgp_on_vr(self.vrs[1]['vr_sess'], rtr_id=self.vr_lbk_ips[0][1], neighbor=self.sp1_lo1_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][1], self.mask_32bit]])
        self.step.genStep("Configure bgp on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        red_vrf_bgp_config = {'rtr_id': self.sp1_lo1_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[1], **red_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[1]))
        red_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][1], 'lcl_interface': 'lo1', 'remote_as': self.vr_asn,
                                      'rtmap_inbound': self.red_bgp_rtmap_in, 'rtmap_outbound': self.red_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[1], **red_vrf_bgp_nbr_config)

        self.step.genStep("Configure bgp on VR %s" % self.sp1_blue_vrf_vr)
        self.config_bgp_on_vr(self.vrs[2]['vr_sess'], rtr_id=self.vr_lbk_ips[0][2], neighbor=self.sp1_lo2_ip, asn=self.vr_asn,
                              remote_asn=self.sp1_asn, networks=[[self.vr_lbk_ips[1][2], self.mask_32bit]])
        self.step.genStep("Configure bgp on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[2]))
        blue_vrf_bgp_config = {'rtr_id': self.sp1_lo2_ip, 'asn': self.sp1_asn}
        self.config_bgp_on_sp(self.sp1, vrfname=self.vrfs[2], **blue_vrf_bgp_config)
        self.step.genStep("Configure bgp neighbour on appliance %s for vrf %s" % (self.sp1['name'], self.vrfs[2]))
        blue_vrf_bgp_nbr_config = {'n_ip': self.vr_lbk_ips[0][2], 'lcl_interface': 'lo2', 'remote_as': self.vr_asn,
                                  'rtmap_inbound': self.blue_bgp_rtmap_in, 'rtmap_outbound': self.blue_bgp_rtmap_out}
        self.config_bgp_neighbor_on_sp(self.sp1, vrfname=self.vrfs[2], **blue_vrf_bgp_nbr_config)

        # Configure OSPF in Default vrf
        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp, redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf)
        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)

        time.sleep(30)
        # Verify bgp neighbor status
        self.step.genStep("Verify bgp neighbor status")
        nbr_ip_list = [self.vr_lbk_ips[0][0], self.vr_lbk_ips[0][1], self.vr_lbk_ips[0][2]]
        for nbr_ip, vrf in zip(nbr_ip_list, self.vrfs):
            assert_true(self.ValidateBGPStatus(nbr_ip, appliance=self.spsessions[0], vrf_name=vrf, retry=20))

        # Verify ospf neighbor status
        self.step.genStep("Verify ospf neighbor state")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.default_vrf_vr_intf_to_sp1_ip]))
        time.sleep(30)
        # Verify routes for different vrfs on remote peer
        subnet_list = {self.default_vrf: [self.ospf_route_default],
                       self.red_vrf: [self.bgp_route_red],
                       self.blue_vrf: [self.static_route_prefix]}
        for vrf in self.vrfs:
            self.step.genStep("Verify the routes that should be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            for subnet in subnet_list[vrf]:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if subnet_found:
                        break
                    time.sleep(10)
                assert_true(subnet_found, "Subnet %s not found in vrf %s on remote peer %s" % (subnet, vrf, self.sp2['name']))

        not_to_be_found_subnet_list = {self.default_vrf: [self.static_route_prefix, self.bgp_route_default],
                                       self.red_vrf: [self.static_route_prefix],
                                       self.blue_vrf: [self.bgp_route_blue]}
        for vrf in self.vrfs:
            self.step.genStep("Verify the routes that should not be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            logging.info("Following subnets should not be found in vrf %s: %s" % (vrf, not_to_be_found_subnet_list[vrf]))
            for subnet in not_to_be_found_subnet_list[vrf]:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if not subnet_found:
                        break
                    time.sleep(10)
                assert_false(subnet_found, "Subnet %s found in vrf %s on remote peer %s, this is not expected" % (subnet, vrf, self.sp2['name']))

        # Now, allow local routes for vrfs Default and Red
        self.step.genStep("Now, allow local routes for vrfs %s and %s" % (self.default_vrf, self.red_vrf))
        self.step.genStep("And, allow bgp routes for vrf %s" % self.blue_vrf)
        rtmaps = {self.rtmap_default: [[10, "local", "permit"], [20, "ospf", "permit"], [30, "bgp", "deny"]],
                  self.rtmap_red: [[10, "local", "permit"], [20, "ospf", "deny"], [30, "bgp", "permit"]],
                  self.rtmap_blue: [[10, "local", "permit"], [20, "ospf", "deny"], [30, "bgp", "permit"]]}
        for rtmap in rtmaps:
            for i in range(3):
                prio = rtmaps[rtmap][i][0]
                src_proto = rtmaps[rtmap][i][1]
                action = rtmaps[rtmap][i][2]
                self.add_redistribution_map(self.sp1, rtmap, map_type="subshare-out", prio=prio, src_proto=src_proto,
                                            action=action)
        time.sleep(30)
        subnet_list = {self.default_vrf: [self.ospf_route_default, self.static_route_prefix],
                       self.red_vrf: [self.bgp_route_red, self.static_route_prefix],
                       self.blue_vrf: [self.static_route_prefix, self.bgp_route_blue]}
        not_to_be_found_subnet_list = {self.default_vrf: [self.bgp_route_default], self.red_vrf: [], self.blue_vrf: []}

        for vrf in self.vrfs:
            self.step.genStep("Verify the new list of routes that should be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            for subnet in subnet_list[vrf]:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if subnet_found:
                        break
                    time.sleep(10)
                assert_true(subnet_found, "Subnet %s not found in vrf %s on remote peer %s" % (subnet, vrf, self.sp2['name']))
        for vrf in self.vrfs:
            self.step.genStep("Verify the new list of routes that should not be found on remote peer %s in vrf %s" % (self.sp2['name'], vrf))
            logging.info("Following subnets should not be found in vrf %s: %s" % (vrf, not_to_be_found_subnet_list[vrf]))
            for subnet in not_to_be_found_subnet_list[vrf]:
                for i in range(5):
                    subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                    if not subnet_found:
                        break
                    time.sleep(10)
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
        self.step.genStep("Unconfigure BGP on VRs %s" % ", ".join(self.sp1['vr_names']))
        self.unconfig_bgp_on_vr(self.vrs[0]['vr_sess'])
        self.unconfig_bgp_on_vr(self.vrs[1]['vr_sess'])
        self.unconfig_bgp_on_vr(self.vrs[2]['vr_sess'])
        self.step.genStep("Unconfigure BGP on appliance %s from vrfs %s" % (self.sp1['name'], ", ".join(self.vrfs)))
        for vr_num, vrf in enumerate(self.vrfs):
            self.unconfig_bgp_neighbor_on_sp(self.sp1, vrfname=vrf, nbr_ip=self.vr_lbk_ips[0][vr_num])
            self.unconfig_bgp_on_sp(self.sp1, vrfname=vrf)
        self.step.genStep("Unconfigure OSPF on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        self.disable_ospf(self.sp1, segment='Default', del_areas_intf=True, interfaces=[self.sp1_intf_to_default_vrf_vr], areas=[self.ospf_area_sp])
        self.step.genStep("Unconfigure OSPF from VR %s" % self.vrs[0]['name'])
        cmd_list = ['conf t', 'no router ospf %s' % self.ospf_pr_id, 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Unonfigure static routes on VRs to reach loopback ip (rtr id) of appliance")
        cmd_list1 = ['conf t', 'no ip route %s 255.255.255.255 %s' % (self.sp1_lo0_ip, self.sp1_intf_to_default_vrf_vr_ip), 'exit']
        cmd_list2 = ['conf t', 'no ip route %s 255.255.255.255 %s' % (self.sp1_lo1_ip, self.sp1_intf_to_red_vrf_vr_ip), 'exit']
        cmd_list3 = ['conf t', 'no ip route %s 255.255.255.255 %s' % (self.sp1_lo2_ip, self.sp1_intf_to_blue_vrf_vr_ip), 'exit']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list1)
        self.config_vr(self.vrs[1]['vr_sess'], cmd_list=cmd_list2)
        self.config_vr(self.vrs[2]['vr_sess'], cmd_list=cmd_list3)
