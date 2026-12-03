import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import FlowsHelpers


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_route_with_nexthop_advertise_ILRM
]
class TestRouteWithNexthopAdvertise(FlowsHelpers, TestCase):
    """
    VXOA-41856: Verify route with nexthop can be created and advertised to peer
    author: Natasha
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(
            os.path.dirname(sys.modules[self.__class__.__module__].__file__) + "/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.step.genStep("Setup: Create appliances sessions.")
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.subnet = self.tb_para['TGB-ETH1']
        self.nexthop = self.tb_para['ECVA-WAN0-NEXTHOP']
        self.metric = random.randint(1, 50)
        self.beyond_817 = compareApplianceVersion(self.spsessions[0], '8.1.7')
        self.beyond_8191 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))
        self.beyond_821 = compareApplianceVersion(self.spsessions[0], '8.2.1')
        self.tunnel = "underlay_tunnel_%s" % genRandomChar("alphabet", 5)
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_route_with_nexthop_advertise_ILRM(self):
        self.step.genStep("Delete and re-built the default tunnel")
        deleteTunnel(self.spsessions)
        self.configOrchTunnels()
        self.step.genStep("On spa create undrlay tunnel")
        self.__createUnderlayTunnel()

        self.step.genStep("On spa, verify one tunnel is up and active.")
        self.verifyTunnelsUpCount([self.spsessions[0]], 1)

        self.step.genStep("On both appliances, enable subnet sharing and add local subnets.")
        for spsession in self.spsessions:
            configSubnetsSharing(spsession)
            configLocalSubnetsSharing(spsession)

        self.step.genStep("On spa, add a wan side subnet(subnet: %s, nexthop: %s, metric: %s) with advertise enabled." % (self.subnet, self.nexthop, self.metric))
        if self.beyond_817:
            self.spsessions[0].execute("subnet %s/32 nexthop %s" % (self.subnet, self.nexthop))
            time.sleep(10)
            self.spsessions[0].execute("subnet %s/32 nexthop %s metric %s" % (self.subnet, self.nexthop, self.metric))
            time.sleep(10)
            if self.beyond_821:
                self.spsessions[0].execute("rtmap default_rtmap_to_subsh 65532 set setstr action:permit")
                time.sleep(10)
            else:
                self.spsessions[0].execute("subnet %s/32 nexthop %s advertize enable" % (self.subnet, self.nexthop))
                time.sleep(10)
        else:
            self.spsessions[0].execute("subnet %s/32 metric %s" % (self.subnet, self.metric))
            time.sleep(10)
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
            if self.beyond_821:
                pass
            else:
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
            time.sleep(10)
            subnet_rest = applianceGetBySp(RestURL.SUBNETS3_ALL, self.sps[1])
            time.sleep(10)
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

    def __createUnderlayTunnel(self):
        self.step.genStep("On spa, create underlay tunnel '%s' with local ip: %s, remote ip: %s." % (
        self.tunnel, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0']))
        self.spsessions[0].execute("interface tunnel %s create %s %s 32 auto gre" % (
        self.tunnel, self.tb_para['ECVA-WAN0'], self.tb_para['ECVB-WAN0']))
        self.spsessions[0].execute("interface tunnel %s ipsec enable" % self.tunnel)
        self.spsessions[0].execute("interface tunnel %s admin up" % self.tunnel)

        self.step.genStep("On spb, create underlay tunnel '%s' with local ip: %s, remote ip: %s." % (
        self.tunnel, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0']))
        self.spsessions[1].execute("interface tunnel %s create %s %s 32 auto gre" % (
        self.tunnel, self.tb_para['ECVB-WAN0'], self.tb_para['ECVA-WAN0']))
        self.spsessions[1].execute("interface tunnel %s ipsec enable" % self.tunnel)
        self.spsessions[1].execute("interface tunnel %s admin up" % self.tunnel)

        self.step.genStep("On spa, verify underlay tunnel '%s' is up within 30 seconds." % self.tunnel)
        assert_true(self.verifyTunnelUp(tunnel=self.tunnel, loops=7, interval=30), "Underlay tunnel doesn't come up in 30 seconds.")

    def verifyTunnelUp(self, tunnel, loops=5, interval=10, other_app='no'):
        # Below variables should be defined in test case
        # self.spsessions[0], self.spsessions[1]: sessions of appliance A, B
        self.step.genInfo("Verify tunnel %s is up." % tunnel)
        spsession = self.spsessions[0] if other_app == 'no' else self.spsessions[1]
        for i in range(loops):
            state = spsession.execute("show interfaces tunnel %s summary" % tunnel)
            if "Up - " in state:
                return True
            time.sleep(interval)
        return False

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete subnet.")
            if self.beyond_817:
                self.spsessions[0].execute("no subnet %s/32 nexthop %s" % (self.subnet, self.nexthop))
            else:
                self.spsessions[0].execute("no subnet %s/32" % self.subnet)
            deleteTunnel(self.spsessions)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def configOrchTunnels(self):
        self.step.genStep("Create a passthrough tunnel that is exepected to be created when the appliances are discovered by Orch")
        interface = ["LAN0", "WAN0"]
        for i, session in enumerate(self.spsessions):
            if "ECVA" in self.spsessions[i].hostname:
                appliance = "ECVA"
            else:
                appliance = "ECVB"
            for j, intf in enumerate(interface, start=1):
                cmd = [f'interface tunnel passThrough_{j} create {self.tb_para[f"{appliance}-{intf}"]} 0.0.0.0 100 auto no_encap',
                   f'interface tunnel passThrough_{j} admin up',
                   f'interface tunnel passThrough_{j} alias Passthrough_{intf.lower()}',
                   f'interface tunnel passThrough_{j} control-packet dscp be',
                   f'interface tunnel passThrough_{j} gms-marked',
                   f'interface tunnel passThrough_{j} gre-protocol 2048',
                   f'interface tunnel passThrough_{j} max-bandwidth 0',
                   f'interface tunnel passThrough_{j} nat-mode none',
                   f'interface tunnel passThrough_{j} packet coalesce enable',
                   f'interface tunnel passThrough_{j} packet coalesce wait 0',
                   f'interface tunnel passThrough_{j} packet fec disable',
                   f'interface tunnel passThrough_{j} packet fec ratio 1:10',
                   f'interface tunnel passThrough_{j} packet reorder wait 100',
                   f'interface tunnel passThrough_{j} peer-name unassigned',
                   f'interface tunnel passThrough_{j} tag-name {intf.lower()}',
                   f'interface tunnel passThrough_{j} threshold fastfail disable',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait base-ms 150',
                   f'interface tunnel passThrough_{j} threshold fastfail-wait rtt-x 2',
                   f'interface tunnel passThrough_{j} threshold jitter 0',
                   f'interface tunnel passThrough_{j} threshold latency 0',
                   f'interface tunnel passThrough_{j} threshold loss 0.000000',
                   f'interface tunnel passThrough_{j} threshold retry-count 30',
                   f'interface tunnel passThrough_{j} udp-flow 256',
                   f'interface tunnel passThrough_{j} udp-port 4163']
            list([session.execute(x, timeout=60) for x in cmd])
            session.execute("write mem")
        time.sleep(20)
