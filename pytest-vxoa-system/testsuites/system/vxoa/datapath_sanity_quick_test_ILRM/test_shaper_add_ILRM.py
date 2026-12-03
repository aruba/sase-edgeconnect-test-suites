import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.sanity_quick_test_ILRM,
    pytest.mark.test_shaper_add_ILRM
]
class TestShaperAdd(TestCase):
    """
    VXOA-41854: Verify inbound shaper with different interfaces can be created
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
        self.interfaces = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])['modeIfs']
        self.interface = [i["ifName"] for i in self.interfaces if 'wan' in i["ifName"]]
        self.direction = self.drive_data['shaper_dir']
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond815 = compareApplianceVersion(self.spsessions[0], "8.1.5")
        self.skip_errors = False if os.getenv("SKIP_ERRORS") == 'FALSE' else True

    def test_shaper_add_ILRM(self):
        if self.beyond815:
            self.configOrchTunnels()
            for dir in self.direction:
                for intf in self.interface:
                    self.step.genStep("Add %s shaper for interface %s." % (dir, intf))
                    exp_shaper = []
                    for i in range(1,11):
                        self.step.genStep("Traffic class %s." % i)
                        priority = random.randint(1,10)
                        min_bw_pc = random.randint(1,100)
                        min_bw_ab = random.randint(0,10000000)
                        excess_weight = random.randint(1,10000)
                        max_bw_pc = random.randint(1,100)
                        max_bw_ab = random.randint(0,10000000)
                        max_wait_time = random.randint(1,1000000)
                        rate_limit = random.randint(0,4000000000)
                        if self.beyond817:
                            self.step.genStep("Set priority: %s, min bw percentage: %s, min bw absolute: %s, excess weight: %s, max bw percentage: %s, max bw absolute: %s, max wait time: %s, rate limit: %s."
                                              % (priority, min_bw_pc, min_bw_ab, excess_weight, max_bw_pc, max_bw_ab, max_wait_time, rate_limit))
                            exp_shaper.append([str(i), priority, min_bw_pc, min_bw_ab, excess_weight, max_bw_pc, max_bw_ab, max_wait_time, rate_limit])
                            self.spsessions[0].execute("shaper %s %s traffic-class %s max-bandwidth-abs %s" % (dir, intf, i, max_bw_ab))
                            self.spsessions[0].execute("shaper %s %s traffic-class %s min-bandwidth-abs %s" % (dir, intf, i, min_bw_ab))
                        else:
                            self.step.genStep("Set priority: %s, min bw percentage: %s, excess weight: %s, max bw percentage: %s, max wait time: %s, rate limit: %s."
                                              % (priority, min_bw_pc, excess_weight, max_bw_pc, max_wait_time, rate_limit))
                            exp_shaper.append([str(i), priority, min_bw_pc, excess_weight, max_bw_pc, max_wait_time, rate_limit])
                        self.spsessions[0].execute("shaper %s %s traffic-class %s excess-weight %s" % (dir, intf, i, excess_weight))
                        self.spsessions[0].execute("shaper %s %s traffic-class %s flow-rate-limit %s" % (dir, intf, i, rate_limit))
                        self.spsessions[0].execute("shaper %s %s traffic-class %s max-bandwidth %s" % (dir, intf, i, max_bw_pc))
                        self.spsessions[0].execute("shaper %s %s traffic-class %s max-wait %s" % (dir, intf, i, max_wait_time))
                        self.spsessions[0].execute("shaper %s %s traffic-class %s min-bandwidth %s" % (dir, intf, i, min_bw_pc))
                        self.spsessions[0].execute("shaper %s %s traffic-class %s priority %s" % (dir, intf, i, priority))

                    self.step.genStep("Verify %s shaper for interface %s is added correctly via checking REST URL." % (dir, intf))
                    act_shaper = self.__getShaper(dir, intf)
                    self.step.genInfo("Act: %s, exp: %s." % (act_shaper, exp_shaper))
                    assert_true(assertRecordsEqual(act_shaper, exp_shaper), "Shaper data isn't expected. current data: %s, expected data: %s." % (act_shaper, exp_shaper))
        else:
            self.step.genStep("Skip this test since this feature is only supported with 8.1.5+.")

    def __getShaper(self, direction, interface):
        shaper_raw = applianceGet(RestURL.SHAPERS_INBOUND)
        self.step.genInfo("Raw shaper rest data: %s." % shaper_raw)
        try:
            shaper_raw = shaper_raw[interface]['traffic-class']
        except KeyError:
            self.step.genInfo("Failed to get shaper rest data with keys ['%s']['traffic-class']" % interface)
        shaper = []
        for id,tc in list(shaper_raw.items()):
            if self.beyond817:
                shaper.append([id,tc['priority'],tc['min_bw'],tc['min_bw_abs'],tc['excess'],tc['max_bw'],tc['max_bw_abs'],tc['max_wait'],tc['flow_limit']])
            else:
                shaper.append([id, tc['priority'], tc['min_bw'], tc['excess'], tc['max_bw'], tc['max_wait'], tc['flow_limit']])
        return shaper

    def tearDown(self):
        try:
            self.step.genStep("Restore settings.")
            self.step.genStep("Delete shapers.")
            for dir in self.direction:
                for intf in self.interface:
                    self.spsessions[0].execute("no shaper %s %s" % (dir, intf))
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
