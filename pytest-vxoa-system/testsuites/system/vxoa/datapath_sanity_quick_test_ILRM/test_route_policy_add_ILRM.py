import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_route_policy_add_ILRM
]
class TestRoutePolicyAdd(TestCase):
    """
    VXOA-41858: Verify route policy with multiple fields configured could be created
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
        self.priority = random.randint(1,1000)
        self.src_domain = random.choice(self.drive_data['domain'])
        self.dst_domain = random.choice(self.drive_data['domain'])
        self.src_address_map = random.choice(self.drive_data['address_map'])
        self.dst_address_map = random.choice(self.drive_data['address_map'])
        self.src_location = random.choice(self.drive_data['location'])
        self.dst_location = random.choice(self.drive_data['location'])
        self.src_ip = "%s/32" % self.tb_para['TGA-ETH1']
        self.dst_ip = "%s/32" % self.tb_para['TGB-ETH1']
        self.src_port = str(random.randint(1,100))
        self.dst_port = str(random.randint(1,100))
        self.interface = random.choice(self.drive_data['interface'])
        self.application = random.choice(self.drive_data['application'])
        self.protocol = random.choice(self.drive_data['protocol'])
        self.dscp = random.choice(self.drive_data['dscp'])
        deleteTunnel(self.spsessions)
        self.tunnel = "underlay_tunnel_%s" % genRandomChar("alphabet", 5)
        self.destination = random.choice(self.drive_data['destination'])
        self.priority2 = random.randint(1001,2000)
        self.acl = genRandomChar("alphabet", 8)
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_route_policy_add_ILRM(self):
        self.configOrchTunnels()
        self.step.genStep("On spa create undrlay tunnel")
        self.__createUnderlayTunnel()
        self.step.genStep("On spa, add route policy with multiple machstr configured - \
         priority: %s, src domain: %s, dst domain: %s, \
         src address map: %s, dst address map: %s, \
         src location: %s, dst location: %s, src ip subnet: %s, \
         dst ip subnet: %s, protocol: %s, application: %s, \
         interface: %s, src port: %s, dst port: %s, destination: %s."
                          % (self.priority,
                            self.src_domain, self.dst_domain,
                            self.src_address_map, self.dst_address_map,
                            self.src_location, self.dst_location,
                            self.src_ip, self.dst_ip,
                            self.protocol, self.application, self.interface,
                            self.src_port, self.dst_port, self.destination))
        self.spsessions[0].execute("route-map map1 %s match matchstr " % self.priority
                                   +"src_dns:%s,dst_dns:%s," % (self.src_domain, self.dst_domain)
                                   +"src_service:%s,dst_service:%s," % (self.src_address_map, self.dst_address_map)
                                   +"src_geo:%s,dst_geo:%s," % (self.src_location, self.dst_location)
                                   +"src_ip:%s,dst_ip:%s," % (self.src_ip, self.dst_ip)
                                   +"protocol:%s," % self.protocol
                                   +"application:%s," % self.application
                                   +"vlan:%s," % self.interface
                                   +"src_port:%s,dst_port:%s" % (self.src_port, self.dst_port))
        self.spsessions[0].execute("route-map map1 %s set %s" % (self.priority, self.destination))

        self.step.genStep("On spa, add route policy with acl configured - \
          priority: %s, acl: %s, destination: %s." % (self.priority2, self.acl, self.tunnel))
        self.spsessions[0].execute("access-list %s 1 permit protocol ip any any" % self.acl)
        self.spsessions[0].execute("route-map map1 %s match acl %s" % (self.priority2, self.acl))
        self.spsessions[0].execute("route-map map1 %s set tunnel %s" % (self.priority2, self.tunnel))

        self.step.genStep("Verify route policy are added successfully by checking rest url.")
        route_map_rest = applianceGet(RestURL.ROUTE_MAPS+'/map1')
        self.step.genInfo("Route policies rest data: %s." % route_map_rest)

        self.step.genStep("Verify the first rule is added correctly.")
        rule1_match = route_map_rest['prio'][str(self.priority)]['match']['0']
        rule1_set = route_map_rest['prio'][str(self.priority)]['set']['0']
        self.__assert("src domain", rule1_match['src_dns'], self.src_domain)
        self.__assert("dst domain", rule1_match['dst_dns'], self.dst_domain)
        self.__assert("src address map", rule1_match['src_service'], self.src_address_map)
        self.__assert("dst address map", rule1_match['dst_service'], self.dst_address_map)
        self.__assert("src location", rule1_match['src_geo'], self.src_location)
        self.__assert("dst location", rule1_match['dst_geo'], self.dst_location)
        self.__assert("src ip subnet", rule1_match['src_ip'], self.src_ip)
        self.__assert("dst ip subnet", rule1_match['dst_ip'], self.dst_ip)
        self.__assert("protocol", rule1_match['protocol'], self.protocol)
        self.__assert("application", rule1_match['application'], self.application)
        self.__assert("interface", rule1_match['vlan'], self.interface)
        self.__assert("src port", rule1_match['src_port'], self.src_port)
        self.__assert("dst port", rule1_match['dst_port'], self.dst_port)
        if self.destination == self.drive_data['destination'][0]:
            self.step.genStep("When desination is %s, auto optimized should be set." % self.destination)
            assert_true(rule1_set['auto_ena'])
        elif self.destination == self.drive_data['destination'][1]:
            self.step.genStep("When destination is %s, passthrough unshaped should be set." % self.destination)
            assert_true(rule1_set['passthru_ena'], "It should be passthrough unshaped.")
            assert_false(rule1_set['passthru_shape_ena'], "It should be passthrough unshaped.")
        elif self.destination == self.drive_data['destination'][2]:
            self.step.genStep("When destination is %s, passthrough shaped should be set." % self.destination)
            assert_true(rule1_set['passthru_ena'], "It should be passthrough shaped.")
            assert_true(rule1_set['passthru_shape_ena'], "It should be passthrough shaped.")
        elif self.destination == self.drive_data['destination'][3]:
            self.step.genStep("When destination is %s, drop should be set." % self.destination)
            assert_true(rule1_set['drop_ena'], "It should be drop.")

        self.step.genStep("Verify the second rule with the acl configured is added correctly.")
        rule2_match = route_map_rest['prio'][str(self.priority2)]['match']['0']
        rule2_set = route_map_rest['prio'][str(self.priority2)]['set']['0']
        self.__assert("acl", rule2_match['acl'], self.acl)
        self.__assert("destination", rule2_set['tun_pri'], self.tunnel)

    def __assert(self, name, rest_data, exp_data):
        self.step.genStep("Verify %s - rest data: %s, expect data: %s." % (name, rest_data, exp_data))
        assert_equal(rest_data, exp_data, "Data of %s is not correct - rest data: %s, expect data: %s." % (name, rest_data, exp_data))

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

    def verifyTunnelUp(self, tunnel, loops=24, interval=10, other_app='no'):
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
            self.step.genStep("Delete all route policies.")
            deleteRoutePolicies(self.spsessions[0])
            self.step.genStep("Delete the acl.")
            self.spsessions[0].execute("no access-list %s" % self.acl)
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
