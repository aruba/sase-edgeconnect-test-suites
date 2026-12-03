import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_06_vrf_auto_advertise_local_lan_subnets_tc02
]
class Test06VrfAutoAdvertiseLocalLANSubnetsTC02(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Enable "Automatically advertise local LAN subnets" for VRF "Default" & disable this for Red VRF;
    Verify appliance redistributes local (connected) routes in vrf "Default" to other peers in same vrf.
    Now, disable it for "Default" vrf as well and verify subnet advertisement.
    VXOA-56421	Testcase to verify auto advertisement of local lan subnets tc02
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        pass

    def test_06_vrf_auto_advertise_local_lan_subnets_tc02(self):
        # Create/update route maps to associate with different segments
        self.step.genStep("Create/update route maps to associate with vrfs %s & %s" % (self.default_vrf, self.red_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        # Enable SubnetSharing per vrf, disable auto advertise local lan subnets for vrf Red & enable it for vrf Default
        self.step.genStep("Associate subnet share maps to vrfs and enable auto advertise local subnets for vrf %s and disable it for vrf %s" % (self.default_vrf, self.red_vrf))
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default, add_local_lan=True)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red, add_local_lan=False)

        time.sleep(30)
        # Verify connected lan subnet is advertised to remote peer in vrf Default
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.step.genStep("Verify connected lan subnet %s in vrf %s is advertised to remote peer %s" % (lan_subnet, self.default_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=lan_subnet, vrf=self.default_vrf)
        assert_true(subnet_found, "With auto advertise local lan subnets enabled in vrf %s, lan subnet %s is not found on remote peer %s" % (self.default_vrf, lan_subnet, self.sp2['name']))

        # Verify connected lan subnet is not advertised to remote peer in vrf Red
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_red_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.step.genStep("Verify connected lan subnet %s in vrf %s is not advertised to remote peer %s" % (lan_subnet, self.red_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=lan_subnet, vrf=self.red_vrf)
        assert_false(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, lan subnet %s is still found on remote peer %s" % (self.red_vrf, lan_subnet, self.sp2['name']))

        # Now, disable "Automatically advertise local LAN subnets" for vrf Default as well
        self.step.genStep("Now, disable automatically advertise local LAN subnets for vrf %s as well" % self.default_vrf)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default, add_local_lan=False)

        time.sleep(30)
        # Now, verify connected lan subnet is not advertised to remote peer in vrf Default
        self.step.genStep("Now verify connected lan subnet is not advertised to remote peer in vrf %s" % self.default_vrf)
        ip, mask = self.get_intf_ip_mask(self.sp1, self.sp1_intf_to_default_vrf_vr)
        lan_subnet = self.derive_nw_from_ip_mask(ip=ip, mask=mask)
        self.step.genStep("Verify connected lan subnet %s in vrf %s is not advertised to remote peer %s" % (lan_subnet, self.default_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=lan_subnet, vrf=self.default_vrf)
        assert_false(subnet_found, "With auto advertise local lan subnets disabled in vrf %s, lan subnet %s is still found on remote peer %s" % (self.default_vrf, lan_subnet, self.sp2['name']))

    def tearDown(self):
        self.step.genStep("Remove/reset redistribution map %s & %s on appliance %s" % (self.rtmap_default, self.rtmap_red, self.sp1['name']))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
