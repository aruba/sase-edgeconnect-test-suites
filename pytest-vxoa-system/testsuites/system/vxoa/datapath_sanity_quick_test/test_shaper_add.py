import pytest
from api.common.apmgm_dependency import *


pytestmark = [
    pytest.mark.sanity_quick_test,
    pytest.mark.test_shaper_add
]
class TestShaperAdd(TestCase):
    """
    VXOA-41854: Verify oubound/inbound shaper with different interfaces can be created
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
        self.interface = []
        self.interface_num = len(applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])['modeIfs'])
        for i in range(self.interface_num): self.interface.append("wan%s" % i)
        self.direction = self.drive_data['shaper_dir']
        self.beyond817 = compareApplianceVersion(self.spsessions[0], "8.1.7")
        self.beyond815 = compareApplianceVersion(self.spsessions[0], "8.1.5")

    def test_shaper_add(self):
        if self.beyond815:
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
        if direction == self.drive_data['shaper_dir'][0]:
            shaper_raw = applianceGet(RestURL.SHAPERS)
        else:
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
