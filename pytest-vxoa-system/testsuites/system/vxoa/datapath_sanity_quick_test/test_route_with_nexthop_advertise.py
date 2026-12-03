import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test,
    pytest.mark.test_route_with_nexthop_advertise
]
class TestRouteWithNexthopAdvertise(FlowsHelpers, TestCase):
    """
    VXOA-41856: Verify route with nexthop can be created and advertised to peer
    author: yizhang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.subnet = self.tb_para['TG2_DPIP']
        self.nexthop = self.tb_para['WANEM_DPIP1']
        self.metric = random.randint(1, 50)
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond_8191 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))

    def test_route_with_nexthop_advertise(self):
        self.step.genStep("On spa, verify one tunnel is up and active.")
        self.verifyTunnelsUpCount([self.spsessions[0]], 1)

        self.step.genStep("On both appliances, enable subnet sharing and add local subnets.")
        for spsession in self.spsessions:
            configSubnetsSharing(spsession)
            configLocalSubnetsSharing(spsession)

        self.step.genStep("On spa, add a wan side subnet(subnet: %s, nexthop: %s, metric: %s) with advertise enabled." % (self.subnet, self.nexthop, self.metric))
        if self.beyond_817:
            self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.subnet, self.nexthop))
            self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (self.subnet, self.nexthop, self.metric))
            self.spsessions[0].execute("subnet %s/32 nexthop %s advertize enable" % (self.subnet, self.nexthop))
        else:
            self.spsessions[0].execute("subnet %s/32 metric %s" % (self.subnet, self.metric))
            self.spsessions[0].execute("subnet %s/32 advertize enable" % self.subnet)

        self.step.genStep("Sleep 60 seconds.")
        time.sleep(60)

        self.step.genStep("Verify subnet is created and advertised to the peer.")
        if self.beyond_8191:
            self.step.genStep("Get local subnet (subnet/mask: %s/32, nexthop: %s, metric: %s.) from rest." % (self.subnet, self.nexthop, self.metric))
            subnet_rest = applianceGetBySp(RestURL.SUBNETS3_CONFIGURED, self.sps[0])
            self.step.genInfo("Raw rest data: %s" % subnet_rest)
            local_subnet = [x for x in list(subnet_rest['prefix'].items()) if x[0] == "%s/32" % self.subnet]
            assert_true(len(local_subnet) == 1, "Failed to get local subnet (%s/32)." % self.subnet)
            local_subnet = local_subnet[0][1] # Get value of dict 'prefix'

            self.step.genInfo("Filtered local subnets rest data %s." % local_subnet)
            self.step.genStep("On spa(local), verify advertised is enabled.")
            assert_equal(local_subnet['advert'], True, "Advertised should be enabled.")
            self.step.genStep("On spa(local), verify metric is %s." % self.metric)
            assert_equal(list(local_subnet['nhop'].values())[0]['interface']['default']['metric'], self.metric, "Metric should be %s." % self.metric)
            self.step.genStep("On spa(local), verify nexthop is %s." % self.nexthop)
            assert_equal(list(local_subnet['nhop'].keys())[0], self.nexthop, "Nexthop should be %s." % self.nexthop)
        else:
            self.step.genStep("Get local subnet (subnet/mask: %s/32, nexthop: %s, metric: %s.) from rest." % (self.subnet, self.nexthop, self.metric))
            subnet_rest = applianceGetBySp(RestURL.SUBNETS_ALL, self.sps[0])
            self.step.genInfo("Raw rest data: %s" % subnet_rest)
            local_subnet = [x for x in subnet_rest['subnets']['entries'] if x['prefix'] == "%s/32" % self.subnet]
            assert_true(len(local_subnet) == 1, "Failed to get local subnet (%s/32)." % self.subnet)
            local_subnet = local_subnet[0]

            self.step.genInfo("Filtered local subnets rest data %s." % local_subnet)
            self.step.genStep("On spa(local), verify advertised is enabled.")
            assert_equal(local_subnet['advert'], True, "Advertised should be enabled.")
            self.step.genStep("On spa(local), verify metric is %s." % self.metric)
            assert_equal(local_subnet['metric'], self.metric, "Metric should be %s." % self.metric)
            if self.beyond_817:
                self.step.genStep("On spa(local), verify nexthop is %s." % self.nexthop)
                assert_equal(local_subnet['nextHop'], self.nexthop, "Nexthop should be %s." % self.nexthop)

        if self.beyond_8191:
            self.step.genStep("Get remote subnet (subnet/mask: %s/32, metric: %s, learned: enabled.) from rest." % (self.subnet, self.metric))
            subnet_rest = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[1])
            self.step.genInfo("Raw rest data: %s" % subnet_rest)
            remote_subnet = [x for x in subnet_rest['subnets']['entries'] if x['state']['prefix'] == "%s/32" % self.subnet]
            assert_true(len(remote_subnet) == 1, "Failed to get remote subnet (%s/32)." % self.subnet)
            remote_subnet = remote_subnet[0]['state']

            self.step.genInfo("Filtered remote subnets rest data %s." % remote_subnet)
            self.step.genStep("On spb(remote), verify learned is enabled.")
            assert_equal(remote_subnet['learned'], True, "Learned should be enabled.")
            self.step.genStep("On spb(remote), verify metric is %s." % self.metric)
            assert_equal(remote_subnet['metric'], self.metric, "Metric should be %s." % self.metric)
        else:
            self.step.genStep("Get remote subnet (subnet/mask: %s/32, metric: %s, learned: enabled.) from rest." % (self.subnet, self.metric))
            subnet_rest = applianceGetBySp(RestURL.SUBNETS_ALL, self.sps[1])
            self.step.genInfo("Raw rest data: %s" % subnet_rest)
            remote_subnet = [x for x in subnet_rest['subnets']['entries'] if x['prefix'] == "%s/32" % self.subnet]
            assert_true(len(remote_subnet) == 1, "Failed to get remote subnet (%s/32)." % self.subnet)
            remote_subnet = remote_subnet[0]

            self.step.genInfo("Filtered remote subnets rest data %s." % remote_subnet)
            self.step.genStep("On spb(remote), verify learned is enabled.")
            assert_equal(remote_subnet['learned'], True, "Learned should be enabled.")
            self.step.genStep("On spb(remote), verify metric is %s." % self.metric)
            assert_equal(remote_subnet['metric'], self.metric, "Metric should be %s." % self.metric)

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete subnet.")
            if self.beyond_817:
                self.spsessions[0].execute("no subnet %s/32 nexthop %s" % (self.subnet, self.nexthop))
            else:
                self.spsessions[0].execute("no subnet %s/32" % self.subnet)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
