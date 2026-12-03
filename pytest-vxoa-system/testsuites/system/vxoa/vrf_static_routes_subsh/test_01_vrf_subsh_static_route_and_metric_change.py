import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vrf_static_route_subsh,
    pytest.mark.test_01_vrf_subsh_static_route_and_metric_change
]
class Test01VrfSubshStaticRouteAndMetricChange(SystemVxoaVRFStaticRouteSubshTemp, TestCase):
    """
    Configure static route in vrf "default" & "Red"; Advertise static route in vrf "default" to remote peers,
    but not in vrf "Red"; Verify only static route in vrf "default" is advertised to remote peers.
    Now, advertise static route in vrf "Red" & verify.
    Now, disable subnet sharing for static route in vrf "Default" & verify.
    Now change metric for static route in vrf "Red" & verify appliance readvertises this route to remote peer with new metric value.
    VXOA-56416	Testcase to verify static route subnet sharing and metric change
    Keywords: VRF Support for Static Routes and Subnet Sharing
    author: lab_user
    """
    def init(self):
        self.interfaces = [self.sp1_intf_to_default_vrf_vr, self.sp1_intf_to_red_vrf_vr]
        self.vrfs = [self.default_vrf, self.red_vrf]

    def test_01_vrf_subsh_static_route_and_metric_change(self):
        # Create/update route maps to associate with different segments
        self.step.genStep("Create/update route maps to associate with different segments")
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="deny")

        # Enable SubnetSharing per vrf
        self.step.genStep("Enable SubnetSharing per vrf")
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.vrfs[0], rtmap_to_subsh=self.rtmap_default)
        self.enable_subnet_sharing_per_vrf(sps=[self.sp1], vrf=self.vrfs[1], rtmap_to_subsh=self.rtmap_red)

        # Create static route in vrfs Default & Red
        self.step.genStep("Create static route in vrfs %s & %s" % (self.vrfs[0], self.vrfs[1]))
        static_route_prefix = self.drive_data['static_route_prefix'][0]
        static_route_prefix = str(static_route_prefix)
        route_params = {self.vrfs[0]: {'nhop': self.tb_params['VR5-G1'], 'interface': 'lan1'},
                        self.vrfs[1]: {'nhop': self.tb_params['VR6-G1'], 'interface': 'lan2'}}
        for vrf in self.vrfs:
            self.create_static_route(self.sp1, subnet=static_route_prefix, vrf=vrf,
                                     nhop=route_params[vrf]['nhop'], interface=route_params[vrf]['interface'])
        self.step.genInfo("Wait for 60 seconds")
        time.sleep(60)
        # Verify routes in vrfs Default and Red on remote peer
        self.step.genStep("Verify presence of advertised static route in vrf %s on appliance %s" % (self.vrfs[0], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[0])
        assert_true(subnet_found, "With subnet sharing enabled for static routes in default vrf, static route not found in remote peer in default vrf")

        self.step.genStep("Verify static route subnet is not present in vrf %s on appliance %s" % (self.vrfs[1], self.sp2['name']))
        subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[1])
        assert_false(subnet_found, "Static route prefix is subnet shared in vrf %s to remote peer %s" % (self.vrfs[1], self.sp2['name']))

        # Modify restribution-map to allow static route sharing in vrf Red
        self.step.genStep("Modify redistribution-map to allow static route sharing in vrf %s" % self.vrfs[1])
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local", action="permit")
        self.step.genInfo("Wait for 60 seconds")
        time.sleep(60)
        # Verify routes on remote peer now for vrf Red
        self.step.genStep("Verify static route is now advertised in vrf %s on appliance %s to appliance %s" % (self.vrfs[1], self.sp1['name'], self.sp2['name']))
        for iter in range(10):
            self.step.genInfo("Iteration: %s/10" % (iter+1))
            subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[1])
            if subnet_found:
                break
            time.sleep(30)
        assert_true(subnet_found, "After redistribution-map update: Expected static route prefix not found in vrf %s on remote peer %s" % (self.vrfs[1], self.sp2['name']))

        # Now, disable subnet sharing in default vrf
        self.step.genStep("Now, disable subnet sharing for local/static routes in vrf %s" % self.vrfs[0])
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="deny")

        self.step.genInfo("Wait for 60 seconds")
        time.sleep(60)
        # Verify routes in vrfs Default and Red on remote peer
        self.step.genStep("With subnet sharing disabled for local/static routes in vrf %s, verify that static route is not found in remote peer in vrf %s" % (self.vrfs[0], self.vrfs[0]))
        subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[0])
        assert_false(subnet_found, "With subnet sharing disabled for local/static routes in vrf %s, static route found in remote peer in vrf %s" % (self.vrfs[0], self.vrfs[0]))

        self.step.genStep("With subnet sharing disabled for static routes in vrf %s, verify there is no impact on vrf %s, "
                        "i.e. verify that static route is found on remote peer in vrf %s"
                        % (self.vrfs[0], self.vrfs[1], self.vrfs[1]))
        subnet_found = self.verify_subnet(self.sp2, subnet=static_route_prefix, vrf=self.vrfs[1])
        assert_true(subnet_found, "With subnet sharing disabled for static routes in vrf %s, static route not found in remote peer in vrf %s" % (self.vrfs[0], self.vrfs[1]))

        # Now, change metric for advertised route in vrf Red
        metric_red = 60
        self.step.genStep("Now, change metric for advertised route in vrf %s to %s" % (self.vrfs[1], metric_red))
        self.add_redistribution_map(self.sp1, self.rtmap_red, map_type="subshare-out", prio="10", src_proto="local",
                                    action="permit", set_metric=metric_red)

        time.sleep(60)
        # After metric change - Verify routes on remote peer
        self.step.genStep("After metric change for vrf %s, verify routes are readvertised with new metric to remote peer" % self.vrfs[1])
        subnet = static_route_prefix
        subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.vrfs[1], metric=metric_red)
        assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s" % (subnet, metric_red, self.sp2['name'], self.vrfs[1]))

        # Enable back subnet sharing for vrf Default
        self.step.genStep("Enable back subnet sharing for vrf %s" % self.vrfs[0])
        self.add_redistribution_map(self.sp1, self.rtmap_default, map_type="subshare-out", prio="10", src_proto="local", action="permit")

        time.sleep(60)
        # Verify metric change for vrf Red has not impacted vrf Default
        self.step.genStep("Verify metric change for vrf Red has not impacted vrf Default")
        metric_default = 50
        subnet = static_route_prefix
        subnet_found = self.verify_subnet(self.sp2, subnet=subnet, vrf=self.vrfs[0], metric=metric_default)
        assert_true(subnet_found, "Subnet %s with metric %s is not found on remote peer %s in vrf %s" % (subnet, metric_default, self.sp2['name'], self.vrfs[0]))

    def tearDown(self):
        self.step.genStep("Delete static routes")
        self.delete_static_routes(self.sp1)
        self.step.genStep("Remove/reset redistribution maps")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_default, map_type="subshare-out")
        self.remove_redistribution_map(self.sp1, rtmap=self.rtmap_red, map_type="subshare-out")
