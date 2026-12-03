import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_11_vrf_default_subsh_map_in_each_vrf
]
class Test11VrfDefaultSubshMapInEachVrf(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Use default route-map in each VRF & verify functionality.
    VXOA-56426	Testcase to verify using default subnet share map in each vrf
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf, self.blue_vrf]

    def test_11_vrf_default_subsh_map_in_each_vrf(self):
        # Create/update route maps to associate with different segments
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        # Enable subnet sharing for each vrf and use default rtmap for each of them
        self.step.genStep("Enable subnet sharing for each vrf and use default rtmap for each of them")
        for vrf in self.vrfs:
            self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=vrf, rtmap_to_subsh=self.rtmap_default,
                                             add_local_lan=True, add_local_wan=True)

        # Create static route in vrfs Default, Red & Blue
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf)
        time.sleep(30)

        # Verify respective connected subnets and static routes in each vrf are advertised to remote peer
        subnet_list = {}
        for vrf, intf in zip(self.vrfs, [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr, self.sp1_intf_to_blue_vrf_vr]):
            ip, mask = self.get_intf_ip_mask(self.sp1, intf)
            lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
            subnet_list[vrf] = [lan_subnet, self.static_route_prefix]
        subnet_list[self.vrfs[0]] += self.sp1_wan_subnets

        for vrf in self.vrfs:
            self.step.genStep("Verify connected subnets and static route in vrf %s are advertised to remote peer %s" % (vrf, self.sp2['name']))
            for subnet in subnet_list[vrf]:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                assert_true(subnet_found, "Subnet %s is not found on remote peer %s in vrf %s" % (subnet, self.sp2['name'], vrf))

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static routes in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Reset redistribution map")
        self.remove_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out")
