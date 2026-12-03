import pytest
import random

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from api.common.vrcli import *


pytestmark = [
    pytest.mark.systemtest_vxoa_addos,
    pytest.mark.test_033_addos_verify_cli_commands
]
class Test033AddosVerifyCliCommands(SystemVxoaAddos, TestCase):
    """
    VXOA-74054 Functional Verify Smart Burst cli commands
    author: gboga
    Test steps:
            1. execute baseline and smart burst cli commands
            2. validate "show ddos baseline-learning all" and "show ddos smart-burst all" commands output

    Feature Name: Adaptive DDOS (ADDOS)
    Support From: 9.5.0+
    """
    def init(self):

        self.nepk_list = self.getAllApplianceID()
        self.baseline_smart_config = getGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0])

    def test_033_addos_verify_cli_commands(self):

        self.init()
        self.step.genStep('Verify Baseline learning cli commands')
        percentile = random.randint(75, 100)
        bl_cycle_interval = random.randint(4, 240)
        training_period = random.randint(7, 56)
        baseline_upper_limit = random.randint(50, 100)
        self.step.genStep('Configure percentile value %s' % percentile)
        self.allspsessions[0].execute("ddos baseline-learning method-type percentile %s" % percentile)
        self.step.genStep('Configure baseline cycle interval value %s' % bl_cycle_interval)
        self.allspsessions[0].execute("ddos baseline-learning cycle-interval %s" % bl_cycle_interval)
        self.step.genStep('Configure model training interval value %s' % training_period)
        self.allspsessions[0].execute("ddos baseline-learning training-period %s" % training_period)
        self.step.genStep('Configure Baseline upper limit value %s' % baseline_upper_limit)
        self.allspsessions[0].execute("ddos baseline-learning min-max-delta %s" % baseline_upper_limit)
        res = self.allspsessions[0].execute("show ddos baseline-learning all")
        self.step.genInfo('baseline learning result : %s' % res)
        assert_true("Baseline_learning        : enabled" in res)
        assert_true("Method type              : percentile" in res)
        assert_true("Method value             : %s" % percentile in res)
        assert_true("Baseline_cycle_interval  : %s Hrs (4 - 240)" % bl_cycle_interval in res)
        assert_true("Baseline_training_period : %s days (7 - 56)" % training_period in res)
        assert_true("Baseline Min_max_delta   : %s " % baseline_upper_limit + "% (50 - 100)" in res)

        tcp_inact_timeout = random.randint(30, 1800)
        head_room = random.randint(5, 100)
        persource_lmt_cb = random.randint(1, 50)
        res_flow_cap_dist = random.choice(["equal", "proportional"])
        excess_burst_cap_lmt = random.randint(30, 100)
        min_rsv_cap_lmt = random.randint(10, 50)

        self.step.genStep('Enable smart burst')
        self.allspsessions[0].execute("ddos smart-burst enable")
        self.step.genStep('Configure TCP inactivity timeout value %s' % tcp_inact_timeout)
        self.allspsessions[0].execute("ddos smart-burst tcp-inactive-timeout %s" % tcp_inact_timeout)
        self.step.genStep('Configure Headroom for baseline-plus value %s' % head_room)
        self.allspsessions[0].execute("ddos smart-burst percentage-headroom %s" % head_room)
        self.step.genStep('Configure Per-source limit committed-burst value %s' % persource_lmt_cb)
        self.allspsessions[0].execute("ddos smart-burst per-source-bc-limit-percent %s" % persource_lmt_cb)
        self.step.genStep('Configure Reserve flow capacity distribution value %s' % res_flow_cap_dist)
        self.allspsessions[0].execute("ddos smart-burst reserve-capacity-distribution %s" % res_flow_cap_dist)
        self.step.genStep('Configure Excess burst credit interval value %s' % excess_burst_cap_lmt)
        self.allspsessions[0].execute("ddos smart-burst excess-burst-credit-period %s" % excess_burst_cap_lmt)
        self.step.genStep('Configure Minimum reserve capacity limit value %s' % min_rsv_cap_lmt)
        self.allspsessions[0].execute("ddos smart-burst min-reserve-capacity-limit-percent %s" % min_rsv_cap_lmt)
        res = self.allspsessions[0].execute("show ddos smart-burst all")
        self.step.genInfo('smart burst result : %s' % res)
        assert_true("Smart Burst                          : Enabled" in res)
        assert_true("TCP inactivity timeout               : %s secs (30 - 1800)" % tcp_inact_timeout in res)
        assert_true("Headroom for baseline-plus           : %s " % head_room + "% (5 - 100)" in res)
        assert_true("Per-source limit committed-burst     : %s " % persource_lmt_cb + "% (1 - 50)" in res)
        assert_true("Reserve flow capacity distribution   : %s" % res_flow_cap_dist in res)
        assert_true("Excess burst credit interval         : %s secs (30 - 100)" % excess_burst_cap_lmt in res)
        assert_true("Minimum reserve capacity limit       : %s " % min_rsv_cap_lmt + "% (10 - 50)" in res)

    def tearDown(self):

        self.step.genInfo("Restore baseline and smart burst default config.")
        postGmsRestSession(GmsRestURL.PROTECTION_PROFILE % self.nepk_list[0], self.baseline_smart_config)
        try:
            self.step.genStep('Close Appliance sessions')
            list(map(lambda x: x.execute("write memory"), self.allspsessions))
            list(map(lambda x: x.close(), self.allspsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)




