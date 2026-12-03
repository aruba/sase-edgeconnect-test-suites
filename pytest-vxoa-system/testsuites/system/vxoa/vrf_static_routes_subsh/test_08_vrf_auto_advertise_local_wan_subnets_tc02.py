import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_08_vrf_auto_advertise_local_wan_subnets_tc02
]
class Test08VrfAutoAdvertiseLocalWanSubnetsTC02(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Enable "Automatically advertise local WAN subnets" in vrf Default; verify all connected WAN subnets are
    advertised to SP peers in Default vrf. Now, enable it for vrf Red and verify that all connected WAN subnets are
    advertised to SP peers in only Default vrf. Now, disable it for both VRFs and verify that connected WAN subnets are
    not advertised to SP peers in any vrf.
    VXOA-56423	Testcase to verify auto advertisement of local wan subnets tc02
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_08_vrf_auto_advertise_local_wan_subnets_tc02(self):
        #self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, vrfs=self.vrfs, zones=self.zones)  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        #self.update_deployment_profile_vrf(self.sp2) # This is called to set labels, vrfs, fwmodes and zones on interfaces

        # Create/update redistribution map to associate with vrf Default and Red
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        # Enable SubnetSharing per vrf, enable auto advertise local wan subnets in vrf Red
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default, add_local_wan=True)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_wan=False)

        time.sleep(30)
        # Verify connected wan subnets are advertised to remote peer in vrf Default
        subnet_list = self.sp1_wan_subnets
        self.step.genStep("Verify connected wan subnets are advertised to remote peer %s in vrf %s" % (self.sp2['name'], self.default_vrf))
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
            assert_true(subnet_found, "With auto advertise local wan subnets in vrf %s, subnet %s is not found on remote peer %s" % (self.default_vrf, subnet, self.sp2['name']))

        self.step.genStep("Verify connected wan subnets are not advertised to remote peer %s in vrf %s" % (self.sp2['name'], self.red_vrf))
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_false(subnet_found, "Wan subnet %s found on remote peer %s in vrf %s" % (subnet, self.sp2['name'], self.red_vrf))

        # Now, enable "Automatically advertise local wan subnets" for vrf Red also
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_wan=True)
        time.sleep(30)

        # Verify even now connected wan subnets are advertised only in Default vrf
        self.step.genStep("Verify even now connected wan subnets are advertised only in Default vrf and not in any other vrf")
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.default_vrf)
            assert_true(subnet_found, "With auto advertise local wan subnets in vrf %s enabled, subnet %s is not found on remote peer %s" % (self.default_vrf, subnet, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_false(subnet_found, "Wan subnet %s found in vrf %s on remote peer %s" % (subnet, self.red_vrf, self.sp2['name']))

        # Now, disable "Automatically advertise local wan subnets" for both Default and Red vrf
        self.step.genStep("Now, disable automatically advertise local wan subnets for both Default and Red vrf")
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default, add_local_wan=False)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_wan=False)
        time.sleep(30)

        # Verify connected wan subnets are not advertised in both Default and Red vrf
        self.step.genStep("Verify connected wan subnets are not advertised in both Default and Red vrf")
        for subnet in subnet_list:
            for vrf in self.vrfs:
                subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=vrf)
                assert_false(subnet_found, "Wan subnet %s found in vrf %s on remote peer %s, unexpected." % (subnet, vrf, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Remove redistribution map %s on appliance %s" % (self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red)
