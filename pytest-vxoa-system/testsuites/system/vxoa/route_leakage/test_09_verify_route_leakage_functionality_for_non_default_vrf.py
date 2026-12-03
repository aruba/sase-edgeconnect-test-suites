import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_09_verify_route_leakage_functionality_for_non_default_vrf
]
class Test09VerifyRouteLeakageFunctionalityForNonDefaultVrf(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Verify that management route configured with outgoing interface part of non-default vrf is not leaked to datapath routing table.
    Make the above interface part of Default vrf and verify that the above route is now leaked to datapath routing table.
    VXOA-60031: Verify that management route configured with outgoing interface part of non default vrf is not leaked to datapath routing table. 
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_09_verify_route_leakage_functionality_for_non_default_vrf(self):
        self.step.genStep("Enable route leakage")
        self.route_leakage(self.spsessions[0], enable=True)
        self.step.genStep("Put %s interface in non-default vrf %s" % (self.interface, self.non_default_vrf))
        self.update_deployment_profile_vrf(self.sps[0], interfaces=[self.interface], 
                 only_vrf_update=True, vrfs=[self.non_default_vrf], zones=self.zones)
        self.step.genStep("Configure non-default static route with nexthop as "
        "datapath outgoing interface which is in non-default vrf")
        self.prefix = self.static_route_prefix.split("/")[0]
        self.mask = self.static_route_prefix.split("/")[1]
        self.spsessions[0].execute("ip route %s /%s %s %s" % (self.prefix, self.mask, self.tg_ip, self.interface))
        time.sleep(20)
        self.step.genStep("Verify that above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("Above added non-default static route is present in management route table")
        self.step.genStep("With Route Leakage Enabled: Verify non-default static route added above with outgoing "
        "interface which is in non-default vrf is not leaked to datapath table. Note, entry will be found but in DOWN state")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip, state='DOWN')
        assert_true(status, "Non-default static route with outgoing interface in non-default vrf is not present in datapath table")
        self.step.genInfo("Non-default static route added above with outgoing \
        interface which is in non-default vrf is present in datapath table with state DOWN")
        self.step.genStep("Make sure the status of this route is DOWN in 'show subnet dump' command output")
        for i in range(5):
            output = self.parse_sh_subnet_dump(self.spsessions[0])
            flags = output[self.static_route_prefix]['flags']
            if flags == 'DOWN':
                break
            time.sleep(10)

        assert_true(flags=='DOWN', "Route status is not DOWN in show subnet dump command output")
        self.step.genInfo("Route status is DOWN in show subnet dump command output")

        self.step.genStep("Put %s interface in default vrf %s" % (self.interface, self.default_vrf))
        self.update_deployment_profile_vrf(self.sps[0], interfaces=[self.interface],
                 only_vrf_update=True, vrfs=[self.default_vrf], zones=self.zones)
        self.step.genStep("Verify that above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("Above added non-default static route is present in management route table")
        self.step.genStep("With Route Leakage Enabled: Verify non-default static route added above with outgoing "
        "interface which is in default vrf is leaked to datapath table. Note, this time state is UP.")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Non-default static route with outgoing interface in default vrf is not present in datapath table")
        self.step.genInfo("Non-default static route added above with outgoing interface which is in default vrf is present in datapath table")
        self.step.genStep("Make sure the status of this route is UP in 'show subnet dump' command output")
        for i in range(5):
            output = self.parse_sh_subnet_dump(self.spsessions[0])
            flags = output[self.static_route_prefix]['flags']
            if flags == 'UP':
                break
            time.sleep(10)
        assert_true(flags=='UP', "Route status is not UP in show subnet dump command output")
        self.step.genInfo("Route status is UP in show subnet dump command output")

    def tearDown(self):
        self.step.genStep("Remove above added non-default static route")
        self.spsessions[0].execute("no ip route %s /%s %s" % (self.prefix, self.mask, self.tg_ip))
        self.step.genStep("Keep route leakage in default state, that is Enabled state")
        self.route_leakage(self.spsessions[0], enable=True)
