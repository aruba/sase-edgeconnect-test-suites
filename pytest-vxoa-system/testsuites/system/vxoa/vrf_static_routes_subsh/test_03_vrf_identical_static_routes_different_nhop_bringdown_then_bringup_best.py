import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_03_vrf_identical_static_routes_different_nhop_bringdown_then_bringup_best
]
class Test03VrfIdenticalStaticRoutesDifferentNhopBringdownThenBringupBest(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure identical static routes pointing to two different nexthop in vrf "Red"; Advertise both routes to remote SP peers;
    Run end-to-end traffic; bring down the best route; verify traffic uses second best route. Now, bring up the best route,
    and verify traffic starts flowing through best route.
    VXOA-56418	Testcase to verify best static route subnet sharing
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        #self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.interfaces = [self.sp1_intf_to_default_vrf_vr]

    def test_03_vrf_identical_static_routes_different_nhop_bringdown_then_bringup_best(self):
        self.step.genStep("For this test, make sp1_intf_to_default_vrf_vr interface %s also part of Red vrf" %
                          self.sp1_intf_to_default_vrf_vr)
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, only_vrf_update=True, vrfs=[self.red_vrf],
                                           zones=["Default"])  # This is called to set labels, vrfs, fwmodes and zones on interfaces
        # Create route map to associate with Red vrf
        self.step.genStep("Create route map to associate with vrf %s" %self.red_vrf)
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        # Enable SubnetSharing for vrf Red
        self.step.genStep("Enable subnet sharing for vrf %s" % self.red_vrf)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red)
        # Create two static routes for the same prefix with different nexthop in vrf Red
        self.step.genStep("Create two static routes for the same prefix with different nexthop and different metric "
                          "in vrf %s" % self.red_vrf)
        nhop1 = self.default_vrf_vr_intf_to_sp1_ip
        nhop2 = self.red_vrf_vr_intf_to_sp1_ip
        for nhop, metric, intf in zip((nhop1, nhop2), (50, 60), (self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr)):
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=self.red_vrf, interface=intf, nhop=nhop, metric=metric, via_cli=True)

        time.sleep(60)
        # Verify remote peer has best route in vrf Red, i.e. one with lower metric
        self.step.genStep("Verify presence of advertised static route with lower metric (50) in vrf %s on appliance %s" % (self.red_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=self.red_vrf, metric=50)
        assert_true(subnet_found, "Static route %s with metric 50 not found on remote peer %s in vrf %s"
                     % (self.static_route_prefix, self.sp2['name'], self.red_vrf))

        # Run traffic

        # TODO: Verify that traffic takes best route
        # Verify traffic at tgb2

        # Bringdown the best route
        self.step.genStep("Bringdown the best route")
        #self.sp1.execute("no subnet %s segment %s nexthop %s interface default metric 50" % (self.static_route_prefix, self.red_vrf, nhop1))
        self.sp1session.execute("interface %s shutdown" % self.sp1_intf_to_default_vrf_vr)

        self.step.genStep("Wait for 60 seconds for subnet sharing update")
        time.sleep(60)
        # Verify remote peer now has second best route in vrf Red, i.e. one with higher metric
        self.step.genStep("Verify presence of advertised static route with higher metric (60) in vrf %s on appliance %s" % (self.red_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=self.red_vrf, metric=60)
        assert_true(subnet_found, "Static route %s with metric 60 not found on remote peer %s in vrf %s"
                     % (self.static_route_prefix, self.sp2['name'], self.red_vrf))

        # TODO: Verify traffic uses second best route
        # Verify traffic at tgb3

        # Now, bringup the best route
        self.step.genStep("Now, bringup the best route")
        #self.sp1.execute("subnet %s segment %s nexthop %s interface default metric 50" % (self.static_route_prefix, self.red_vrf, nhop1))
        self.sp1session.execute("no interface %s shutdown" % self.sp1_intf_to_default_vrf_vr)

        self.step.genStep("Wait for 60 seconds for subnet sharing update")
        time.sleep(60)
        # Verify remote peer again has best route in vrf Red, i.e. one with lower metric
        self.step.genStep("Verify remote peer %s again has best route in vrf Red, i.e. one with lower metric (50)" % (self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=self.red_vrf, metric=50)
        assert_true(subnet_found, "Static route %s with metric 50 not found on remote peer %s in vrf %s"
                     % (self.static_route_prefix, self.sp2['name'], self.red_vrf))

        # Verify that traffic again starts taking best route
        # Verify traffic at tgb2

    def tearDown(self):
        self.step.genStep("Delete static routes in vrf %s" % self.red_vrf)
        self.delete_static_routes(self.sp1, vrf=self.red_vrf)
        self.step.genStep("Remove redistribution map %s" % self.rtmap_red)
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
        self.step.genStep("Move sp1_intf_to_default_vrf_vr interface %s to Default vrf" %
                          self.sp1_intf_to_default_vrf_vr)
        self.update_deployment_profile_vrf(self.sp1, interfaces=self.interfaces, only_vrf_update=True, vrfs=[self.default_vrf],
                                           zones=["Default"])

