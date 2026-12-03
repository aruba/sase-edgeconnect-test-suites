import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_07_vrf_auto_advertise_local_wan_subnets_tc01
]
class Test07VrfAutoAdvertiseLocalWanSubnetsTC01(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Enable "Automatically advertise local WAN subnets" in vrf Default and Red. Verify all connected WAN subnets are
    advertised to SP peers in Default vrf and not in Red vrf. Now, add one more wan interface in vrf Default, and verify
    that this new added interface subnet gets advertised to remote peers in Default vrf.
    VXOA-56422	Testcase to verify auto advertisement of local wan subnets tc01
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        pass

    def test_07_vrf_auto_advertise_local_wan_subnets_tc01(self):
        # Create/update route maps to associate with different segments
        self.step.genStep("Create/update route maps to associate with vrfs %s & %s" % (self.default_vrf, self.red_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out")

        # Enable SubnetSharing per vrf, enable auto advertise local wan subnets in vrf Default
        self.step.genStep("Associate subnet share map with each vrf, and enable auto advertise local wan subnets in vrf %s & %s" % (self.default_vrf, self.red_vrf))
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default, add_local_wan=True)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_wan=True)

        time.sleep(30)
        # Verify connected wan subnets are advertised to remote peer in Default vrf
        subnet_list = self.sp1_wan_subnets
        self.step.genStep("Verify connected wan subnets in vrf %s are advertised to remote peer %s" % (self.default_vrf, self.sp2['name']))
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
            assert_true(subnet_found, "With auto advertise local wan subnets in vrf %s, subnet %s is not found on remote peer %s" % (self.default_vrf, subnet, self.sp2['name']))

        # Now, add new wan interface in Default vrf
        # TODO: Create sub-interface on wan0 of ecvb

        # Verify newly added wan interface subnet is advertised to remote peer in only Default vrf
        # TODO: append subnet of sub-interface created to the self.sp1_wan_subnets
        subnet_list = self.sp1_wan_subnets
        self.step.genStep("Verify newly added wan interface subnet advertised only in Default vrf and not in any other vrf")
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
            assert_true(subnet_found, "With auto advertise local wan subnets in vrf %s, subnet %s is not found on remote peer %s" % (self.default_vrf, subnet, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_false(subnet_found, "Wan subnet %s found in vrf %s on remote peer %s, unexpected." % (subnet, self.red_vrf, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Remove/reset redistribution maps %s & %s on appliance %s" % (self.rtmap_default, self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
