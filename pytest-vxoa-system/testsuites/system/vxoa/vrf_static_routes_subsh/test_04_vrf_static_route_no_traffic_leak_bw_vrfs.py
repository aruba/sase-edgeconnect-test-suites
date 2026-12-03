import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_04_vrf_static_route_no_traffic_leak_bw_vrfs
]
class Test04VrfStaticRouteNoTrafficLeakBwVRFs(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure two static routes for the same prefix pointing to two different nexthop in vrf Default & Red respectively;
    Advertise both routes to remote SP peers; run end-to-end traffic within vrf "Red"; bring down static route
    in vrf "Red"; ensure traffic doesn't leak out to vrf "Default" since it too have same static route.
    VXOA-56419	Testcase to verify no traffic leak between vrfs with static routes
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """

    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]
        self.zones = ["Default", "Default"]

    def test_04_vrf_static_route_no_traffic_leak_bw_vrfs(self):
        # Create/update route maps to associate with Default and Red segments
        self.step.genStep("Create/update route maps to associate with %s and %s vrfs" % (self.default_vrf, self.red_vrf))
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        # Enable SubnetSharing for vrfs Default and Red
        self.step.genStep("Enable subnet sharing for vrfs %s and %s" % (self.default_vrf, self.red_vrf))
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.default_vrf, rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.red_vrf, rtmap_to_subsh=self.rtmap_red)

        # Create two static routes for the same prefix with different next-hop in vrf Default & Red respectively
        self.step.genStep("Create two static routes for the same prefix with different next-hop in vrf %s & %s "
                          "respectively" % (self.default_vrf, self.red_vrf))
        nhop1 = self.default_vrf_vr_intf_to_sp1_ip
        nhop2 = self.red_vrf_vr_intf_to_sp1_ip
        for nhop, vrf in zip((nhop1, nhop2), (self.default_vrf, self.red_vrf)):
            self.create_static_route(self.sp1, subnet=self.static_route_prefix, vrf=vrf, nhop=nhop)

        time.sleep(60)
        # Verify routes in vrfs Default and Red on remote peer
        for vrf in self.vrfs:
            self.step.genStep("Verify presence of advertised static route %s in vrf %s on remote peer %s"
                              % (self.static_route_prefix, vrf, self.sp2['name']))
            subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=vrf)
            assert_true(subnet_found, "Subnet %s not found on remote peer %s in vrf %s"
                        %(self.static_route_prefix, self.sp2['name'], vrf))

        # Run traffic end-to-end traffic within vrf Red
        # TODO:

        # Verify that traffic confines to vrf Red

        # Bringdown static route in vrf Red
        self.step.genStep("Bringdown static route in vrf %s" % self.red_vrf)
        #self.sp1.execute("no subnet %s segment %s nexthop nhop1 interface default metric 50" % (static_route_prefix, self.vrfs[1]))
        self.sp1session.execute("interface %s shutdown" % self.sp1_intf_to_red_vrf_vr)
        time.sleep(60)

        # Verify traffic is not leaked to vrf Default
        # TODO:

        # Bringup static route in vrf Red
        self.step.genStep("Bringup static route in vrf %s" % self.red_vrf)
        #self.sp1.execute("subnet %s segment %s nexthop nhop1 interface default metric 50" % (static_route_prefix, self.vrfs[1]))
        self.sp1session.execute("no interface %s shutdown" % self.sp1_intf_to_red_vrf_vr)
        time.sleep(60)

        # Verify static route on remote peer in vrf Red
        self.step.genStep("After static route bringup, verify it appears in vrf %s on remote peer %s"
                          % (self.red_vrf, self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=self.static_route_prefix, vrf=self.red_vrf)
        assert_true(subnet_found, "After static route bringup, it is not found in vrf %s on remote peer %s" % (self.red_vrf, self.sp2['name']))

        # Verify traffic again starts within Red vrf
        # TODO:

    def tearDown(self):
        for vrf in self.vrfs:
            self.step.genStep("Delete static routes in vrf %s" % vrf)
            self.delete_static_routes(self.sp1, vrf=vrf)
        self.step.genStep("Remove/reset redistribution maps %s & %s" % (self.rtmap_default, self.rtmap_red))
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
