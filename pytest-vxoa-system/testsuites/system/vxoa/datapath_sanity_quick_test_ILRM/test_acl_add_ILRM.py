import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_acl_add_ILRM
]
class TestACLAdd(TestCase):
    """
    VXOA-41857: Verify access-list with multiple fields configured could be created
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
        self.priority = random.randint(1, 1000)
        self.src_domain = random.choice(self.drive_data['domain'])
        self.dst_domain = random.choice(self.drive_data['domain'])
        self.src_address_map = random.choice(self.drive_data['address_map'])
        self.dst_address_map = random.choice(self.drive_data['address_map'])
        self.src_location = random.choice(self.drive_data['location'])
        self.dst_location = random.choice(self.drive_data['location'])
        self.src_ip = "%s/32" % self.tb_para['TGA-ETH1']
        self.dst_ip = "%s/32" % self.tb_para['TGB-ETH1']
        self.src_port = str(random.randint(1, 100))
        self.dst_port = str(random.randint(1, 100))
        self.interface = random.choice(self.drive_data['interface'])
        self.application = random.choice(self.drive_data['application'])
        self.protocol = random.choice(self.drive_data['protocol'])
        self.dscp = random.choice(self.drive_data['dscp'])
        self.acl = genRandomChar("alphabet", 8)
        self.permit = random.choice(self.drive_data['permit'])
        self.step.genStep("Setup: Create tgs sessions.")
        self.tgs_name = ['TGA', 'TGB']
        if self.tgs_name: self.tgs = createSpecificTgInfos(self.tgs_name, 'full')
        for i in range(0, len(self.tgs)):
            self.tgs[i]['datapath_ip'] = self.tb_para["%s-ETH1" % self.tgs_name[i]]
        self.tga = self.tgs[0]
        self.tgb = self.tgs[1]
        self.configFirewall()
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_acl_add_ILRM(self):
        self.addOrchConfig()
        self.step.genStep("On spa, add acl with multiple machstr configured - \
        acl: %s, priority: %s, permit: %s, src domain: %s, \
        dst domain: %s, src address map: %s, dst address map: %s, \
        src location: %s, dst location: %s, src ip subnet: %s, \
        dst ip subnet: %s, protocol: %s, application: %s, \
        interface: %s, src port: %s, dst port: %s."
                          % (self.acl, self.priority, self.permit,
                            self.src_domain, self.dst_domain,
                            self.src_address_map, self.dst_address_map,
                            self.src_location, self.dst_location,
                            self.src_ip, self.dst_ip,
                            self.protocol, self.application, self.interface,
                            self.src_port, self.dst_port))
        self.spsessions[0].execute("access-list %s %s %s matchstr " % (self.acl, self.priority, self.permit)
                                   +"src_dns:%s,dst_dns:%s," % (self.src_domain, self.dst_domain)
                                   +"src_service:%s,dst_service:%s," % (self.src_address_map, self.dst_address_map)
                                   +"src_geo:%s,dst_geo:%s," % (self.src_location, self.dst_location)
                                   +"src_ip:%s,dst_ip:%s," % (self.src_ip, self.dst_ip)
                                   +"protocol:%s," % self.protocol
                                   +"application:%s," % self.application
                                   +"vlan:%s," % self.interface
                                   +"src_port:%s,dst_port:%s" % (self.src_port, self.dst_port))

        self.step.genStep("On spa, verify acl is added successfully by checking rest url.")
        acl_rest = applianceGet(RestURL.ACLS+'/%s' % self.acl)
        self.step.genStep("ACL Rest data: %s." % acl_rest)
        rule = acl_rest['entry'][str(self.priority)]
        self.__assert("src domain", rule['src_dns'], self.src_domain)
        self.__assert("dst domain", rule['dst_dns'], self.dst_domain)
        self.__assert("src address map", rule['src_service'], self.src_address_map)
        self.__assert("dst address map", rule['dst_service'], self.dst_address_map)
        self.__assert("src location", rule['src_geo'], self.src_location)
        self.__assert("dst location", rule['dst_geo'], self.dst_location)
        self.__assert("src ip subnet", rule['src_ip'], self.src_ip)
        self.__assert("dst ip subnet", rule['dst_ip'], self.dst_ip)
        self.__assert("protocol", rule['protocol'], self.protocol)
        self.__assert("application", rule['application'], self.application)
        self.__assert("interface", rule['vlan'], self.interface)
        self.__assert("src port", rule['src_port'], self.src_port)
        self.__assert("dst port", rule['dst_port'], self.dst_port)
        self.__assert("permit", rule['permit'], True if self.permit == self.drive_data['permit'][0] else False)

    def __assert(self, name, rest_data, exp_data):
        self.step.genStep("Verify %s - rest data: %s, expect data: %s." % (name, rest_data, exp_data))
        assert_equal(rest_data, exp_data, "Data of %s is not correct - rest data: %s, expect data: %s." % (name, rest_data, exp_data))

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete the acl.")
            self.spsessions[0].execute("no access-list %s" % self.acl)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

    def addOrchConfig(self):
        self.step.genStep("Adding Orch config")
        for i, session in enumerate(self.spsessions):
            cmds = [x for x in self.sps[i]['orch_config']]
            list([session.execute(x, timeout=60) for x in cmds])
            session.execute("write mem")
        time.sleep(30)

    def configFirewall(self):
        self.step.genStep("Configure firewall on each tg")
        for tg in self.tgs:
            tg['tgsess'].execute("sudo firewall-cmd --add-port=2011/tcp --permanent")
            tg['tgsess'].execute("sudo firewall-cmd --reload")
        self.step.genStep("Configured firewall to allow tcp traffic on port 2011")

