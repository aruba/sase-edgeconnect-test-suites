import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_route_leakage,
    pytest.mark.test_03_verify_functionality_route_leakage_disabled_on_fly
]
class Test03VerifyFunctionalityRouteLeakageDisabledOnFly(SystemVxoaRouteLeakageTemp, TestCase):
    """
    Verify the non-default static routes added to the management table are 
    removed from the datapath routing table when route leakage is disabled on fly
    VXOA-60025: Verify the non-default static routes added to the management table are 
    removed from the datapath routing table when route leakage is disabled on fly
    Keywords: Route Leakage, Import Management Route to Datapath Routing Table
    author: lab_user
    """

    def init(self):
        pass

    def test_03_verify_functionality_route_leakage_disabled_on_fly(self):
        self.step.genStep("Enable route leakage")
        self.route_leakage(self.spsessions[0], enable=True)
        self.step.genStep("Configure non-default static route with nexthop as datapath outgoing interface")
        logging.info("srp is %s" % self.static_route_prefix)
        self.prefix = self.static_route_prefix.split("/")[0]
        self.mask = self.static_route_prefix.split("/")[1]
        self.spsessions[0].execute("ip route %s /%s %s %s" % (self.prefix, self.mask, self.tg_ip, self.interface))
        self.step.genStep("Verify the above added non-default static route is present in management route table")
        status = self.verify_mgmt_route(self.sps[0], route=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "Added non-default route %s is not shown in management route table" % self.static_route_prefix)
        self.step.genInfo("Above added non-default static route is present in management route table")
        self.step.genStep("With Route Leakage Enabled: Verify non-default static route added to management table above is leaked to datapath table")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_true(status, "With Route Leakage Enabled: Non-default static route added to management table is not leaked to datapath table")
        self.step.genInfo("With Route Leakage Enabled: Non-default static route added to management table is leaked to datapath table")
        self.step.genStep("Disable route leakage")
        self.route_leakage(self.spsessions[0], enable=False)
        self.step.genStep("With Route Leakage Disabled On The Fly: Verify non-default static route added to management table is removed from datapath table")
        status = self.verify_dp_subnet(self.sps[0], subnet=self.static_route_prefix, nexthop=self.tg_ip)
        assert_false(status, "With Route Leakage Disabled On The Fly: Non-default static route added to management table is not removed from datapath table")
        self.step.genInfo("With Route Leakage Disabled On The Fly: Non-default static route added before to management table is removed from datapath table")

    def tearDown(self):
        self.step.genStep("Remove above added non-default static route")
        self.spsessions[0].execute("no ip route %s /%s %s" % (self.prefix, self.mask, self.tg_ip))
        self.step.genStep("Keep route leakage in default state, that is Enabled state")
        self.route_leakage(self.spsessions[0], enable=True)
