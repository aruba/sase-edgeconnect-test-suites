import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_19_vrf_match_ospf_prefix_and_tag_in_default_subsh_map_for_default_vrf
]
class Test19VrfMatchOspfPrefixAndTagInDefaultSubshMapForDefaultVrf(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Associate default subnet share map with vrf Default.
    Add a rule in subnet share map to allow specific ospf prefix matching specific tag and deny others.
    VXOA-56434  Testcase to verify matching ospf prefix and tag in default subnet sharing map for default vrf
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.static_route_config_default_vr = ['conf t', 'ip route %s %s %s' % (
                         self.sp1_lo0_ip, self.mask_32bit, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        self.static_route_unconfig_default_vr = ['conf t', 'no ip route %s %s %s' % (
                         self.sp1_lo0_ip, self.mask_32bit, self.sp1_intf_to_default_vrf_vr_ip), 'end']
        self.ospf_tag = "10"
        self.acl_config = ['conf t', "ip access-list standard 1", "permit host %s" % self.vr_lbk_ips[3][0], "end"]
        self.rtmap_default_vr = ['conf t', 'route-map rtmap1 permit 10', 'match ip address 1', 'set tag %s' % self.ospf_tag,
                                 'route-map rtmap1 permit 20', 'end']
        self.metric = 80
        self.rtr_id_sp = self.sp1_lo0_ip
        self.rtr_id_vr = self.vr_lbk_ips[0][0]
        self.ospf_pr_id = 100
        self.ospf_wildcard_mask = '0.0.0.255'
        self.ospf_area_vr = 0
        self.ospf_area_sp = '0.0.0.0'
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        self.default_vrf_vr_intf_to_sp1_nw = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.default_vrf_vr_intf_to_sp1_nw = self.default_vrf_vr_intf_to_sp1_nw.split("/")[0]
        self.vr_ospf_config = {
            'process_id': self.ospf_pr_id,
            'router_id': self.rtr_id_vr,
            'redistribute': ['connected route-map rtmap1', 'static'],
            'networks': [
                [self.default_vrf_vr_intf_to_sp1_nw, self.ospf_wildcard_mask, self.ospf_area_vr]
            ]
        }
        self.subnet_list = [self.vr_lbk_ips[3][0] + "/" + self.prefixlength_32bit]
        self.not_to_be_found_subnet_list = [self.vr_lbk_ips[4][0] + "/" + self.prefixlength_32bit]

    def test_19_vrf_match_ospf_prefix_and_tag_in_default_subsh_map_for_default_vrf(self):
        # self.update_deployment_profile_vrf(self.sp1, all_update=False, interfaces=self.interfaces, vrfs=self.vrfs, zone_update=True, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        # self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        self.step.genStep("Configure static route on %s to reach loopback ip (rtr id) of appliance %s" %
                          (self.vrs[0]['name'], self.sp1['name']))
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_config_default_vr)
        self.step.genStep("Configure static route on appliance %s to reach loopback ip of %s" %
                          (self.sp1['name'], self.vrs[0]['name']))
        self.create_static_route(self.sp1, subnet=self.vr_lbk_ips[0][0] + "/32",
                                 nhop=self.default_vrf_vr_intf_to_sp1_ip, vrf=self.default_vrf)
        self.step.genStep("Create/update redistribution map to associate with Default vrf. Match on ospf prefix "
                          "and ospf tag.")
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio=10, src_proto='ospf',
                                    match_prefix=self.vr_lbk_ips[3][0]+"/32", match_ospf_tag=self.ospf_tag,
                                    action='permit', set_metric=self.metric)
        self.step.genStep("Enable SubnetSharing for vrf %s" % self.default_vrf)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default)

        self.step.genStep("Configure OSPF on appliance %s" % self.sp1['name'])
        self.enable_ospf_sp(self.sp1, segment=self.default_vrf, rtr_id=self.rtr_id_sp,
                            redist_map=self.default_ospf_rtmap)
        self.add_ospf_area_sp(self.sp1, segment=self.default_vrf, area=self.ospf_area_sp)
        self.config_ospf_intfs_sp(self.sp1, self.sp1_intf_to_default_vrf_vr, segment=self.default_vrf)

        self.step.genStep("Configure OSPF on VR %s" % self.sp1_default_vrf_vr)
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.acl_config)
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.rtmap_default_vr)
        self.config_ospf_vr(self.vrs[0]['vr_sess'], config=self.vr_ospf_config)

        time.sleep(100)
        self.step.genStep("Verify ospf neighbor state")
        assert_true(self.isOspfNeighborsStateFull(self.sp1, segment=self.default_vrf, neighbors=[self.default_vrf_vr_intf_to_sp1_ip]))

        self.step.genStep("Verify the ospf routes that should be found on remote peer %s in vrf %s" % (
        self.sp2['name'], self.default_vrf))
        for subnet in self.subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf, metric=self.metric)
            assert_true(subnet_found, "Subnet %s not found in vrf %s on remote peer %s" % (
            subnet, self.default_vrf, self.sp2['name']))

        self.step.genStep("Verify the routes that should not be found on remote peer %s in vrf %s" % (
        self.sp2['name'], self.default_vrf))
        for subnet in self.not_to_be_found_subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf, metric=self.metric)
            assert_false(subnet_found, "Subnet %s found in vrf %s on remote peer %s, this is not expected" % (
            subnet, self.default_vrf, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Unconfigure OSPF on appliance %s for vrf %s" % (self.sp1['name'], self.default_vrf))
        self.disable_ospf(self.sp1, segment='Default', del_areas_intf=True,
                          interfaces=[self.sp1_intf_to_default_vrf_vr], areas=[self.ospf_area_sp])
        self.step.genStep("Unconfigure OSPF from VR %s" % self.vrs[0]['name'])
        cmd_list = ['conf t', 'no router ospf %s' % self.ospf_pr_id, 'no route-map rtmap1', 'no ip access-list 1', 'end']
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=cmd_list)
        self.step.genStep("Delete static routes in vrf %s on appliance %s" % (self.default_vrf, self.sp1['name']))
        self.delete_static_routes(self.sp1, vrf=self.default_vrf)
        self.step.genStep("Delete above created static routes from VR %s" % self.vrs[0]['name'])
        self.config_vr(self.vrs[0]['vr_sess'], cmd_list=self.static_route_unconfig_default_vr)
        self.step.genStep("Reset redistribution map")
        self.remove_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out")

