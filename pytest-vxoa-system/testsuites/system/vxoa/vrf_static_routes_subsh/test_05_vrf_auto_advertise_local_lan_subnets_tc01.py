import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_05_vrf_auto_advertise_local_lan_subnets_tc01
]
class Test05VrfAutoAdvertiseLocalLANSubnetsTC01(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Disable "Automatically advertise local LAN subnets" in vrf "Red"; configure static route(s) for
    few connected LAN subnets & allow sub-share in vrf "Red"; Verify connected LAN subnets are not
    advertised to SP peer(s) but static routes are. Now enable "Automatically advertise
    local LAN subnets" in vrf "Red"; verify all connected LAN subnets in vrf "Red" are advertised to remote peers.
    VXOA-56420	Testcase to verify auto advertisement of local lan subnets tc01
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        pass

    def test_05_vrf_auto_advertise_local_lan_subnets_tc01(self):
        # Create route maps to associate with different segments
        self.step.genStep("Create route maps to associate with vrf %s" % self.red_vrf)
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        # Enable SubnetSharing per vrf, disable auto advertise local lan subnets in vrf Red
        self.step.genStep("Enable subnet sharing for vrf %s and disable auto advertise local lan subnets" % self.red_vrf)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_lan=False)

        # Create static route in vrf Red
        self.step.genStep("Create static route in vrf %s" % self.red_vrf)
        self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=self.red_vrf, nhop=self.red_vrf_vr_intf_to_sp1_ip)

        time.sleep(30)
        # Verify connected lan subnets are not advertised to remote peer in vrf Red
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_red_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        subnet_list = [lan_subnet]
        self.step.genStep("Verify connected lan subnet in vrf %s are not advertised to remote "
                          "peer %s" % (self.red_vrf, self.sp2['name']))
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_false(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, lan subnet %s is found"
                                       " on remote peer %s" % (self.red_vrf, subnet, self.sp2['name']))

        self.step.genStep("Verify static route in vrf %s is still advertised to remote peer %s" % (self.red_vrf, self.sp2['name']))
        subnet_list = [self.static_route_prefix]
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_true(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, static route prefix %s "
                                      "is also not found on remote peer %s" % (self.red_vrf, subnet, self.sp2['name']))

        # Now, enable auto advertise local lan subnets in vrf Red
        self.step.genStep("Now, enable auto advertise local lan subnets in vrf %s" % self.red_vrf)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_lan=True)

        time.sleep(30)
        # Now, verify connected lan subnets and static route both are advertised to remote peer in vrf Red
        self.step.genStep("Now, verify connected lan subnets and static route both are advertised to remote peer %s in "
                          "vrf %s" % (self.sp2['name'], self.red_vrf))
        subnet_list = [self.static_route_prefix, lan_subnet]
        for subnet in subnet_list:
            subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.red_vrf)
            assert_true(subnet_found, "After enabling auto advertise local lan subnets in vrf %s, subnet %s is still not"
                                      " found on remote peer %s" % (self.red_vrf, subnet, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Delete static routes in vrf %s" % self.red_vrf)
        self.delete_static_routes(self.sp1, vrf=self.red_vrf)
        self.step.genStep("Remove redistribution map %s on appliance %s" % (self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out") 
