import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.shaper_b5,
    pytest.mark.systemtest_vxoa_shaper_mini,
    pytest.mark.systemtest_vxoa_shaper,
    pytest.mark.datapath_shaper,
    pytest.mark.test_shaper_absolute_min_bandwidth_recalc_on_if_state_changes_outbound,
    pytest.mark.skip()
]
class TestShaperAbsoluteMinBandwidthRecalcOnIfStateChangesOutbound(SystemVxoaShaperTemp, TestCase):
    """
    VXOA-48553: Verify Shaper option "Recalc on IF State Changes" works correctly

    author: yizhang
    """
    """
    Enhancement VXOA-22013: Shaper is allocating more than min% BW to higher priority traffic classes when using tunnel
    """
    def init(self):
        self.max_bw = 20000
        self.tc = ['1', '2', '3', '4']
        self.prio = ['1', '2', '3', '4']
        self.min_bw_pc = [10, 30, 30, 20]
        self.min_bw_abs = [3000, 0, 0, 5000]
        self.deviation = 0.15

    def getOtherBw(self):
        bw1 = appliancePostBySp(RestURL.REALTIME_STATS, {"type": "tunnel", "name": self.overlay_tunnel[0]['id'], "filter": "0"}, self.sps[0])
        return [bw1]

    def enableRecalcOnIfStateChanges(self, enable=True):
        self.step.genStep("%s option 'Recalc on IF State Changes'." % ("Enable" if enable else "Disable"))
        self.spsessions[0].execute("shaper outbound wan dynamic-bandwidth %s" % ('enable' if enable else 'disable'))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr2", "no system router rtr4"] + [x for x in self.sps[0]['init_script'].splitlines() if 'rtr2' in x or 'rtr4' in x]
        for cmd in cmds: self.spsessions[0].execute(cmd)

    def restoreShaper(self):
        self.step.genInfo("Restore default settings for total wan shaper.")
        if compareApplianceVersion(self.spsessions[0],'8.1.9'):
            def_shaper = {"wan": {"max_bw": self.max_bw, "dyn_bw_enable": 'false', "accuracy": 5000, "enable": 'true', "traffic-class": self.def_tc}}
        else:
            def_shaper = {"wan": {"max_bw": self.max_bw, "accuracy": 5000, "enable": 'true',"traffic-class": self.def_tc}}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS, def_shaper, x), self.sps))
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_INBOUND, {}, x), self.sps))
        def_max_bw = {"max_bw": self.max_bw}
        list(map(lambda x: appliancePostBySp(RestURL.SHAPERS_PASSTHROUGH, def_max_bw, x), self.sps))

        self.step.genStep("Configure interfaces %s bandwith with the max one." % self.direction)
        self.spsessions[0].execute("system router rtr3 ip %s %s-max-bw %s" % (self.tb_params['SP2_APPIP'], self.direction, self.max_bw/2))
        self.spsessions[0].execute("system router rtr4 ip %s %s-max-bw %s" % (self.tb_params['SP5_APPIP'], self.direction, self.max_bw/2))
        self.spsessions[1].execute("system mode bridge bvi0 %s-max-bw %s" % (self.direction, self.max_bw/2))
        self.spsessions[1].execute("system mode bridge bvi1 %s-max-bw %s" % (self.direction, self.max_bw/2))

        self.step.genStep("Erase system network memory.")
        for sess in self.spsessions:
            sess.execute("system network-memory erase")
        self.step.genInfo("Sleep 5 seconds.")
        time.sleep(5)

    def test_shaper_absolute_min_bandwidth_recalc_on_if_state_changes_outbound(self):
        self.restoreOverlay()
        self.applyOverlay('hq')

        peer_name = self.sps[1]['name']
        self.overlay_tunnel = applianceGetBySp('bondedTunnels/aliases?limit=10&matchingAlias=%s' % peer_name, self.sps[0])

        self.initParameters()
        self.restoreShaper() # Allocate 10M for wan0, wan1 interfaces
        self.enableRecalcOnIfStateChanges(False)
        self.configShaper(self.interface)
        self.configQoS()
        self.sendFlows()

        # Phase #1: Verify flows congest full max bandwidth - 20M
        self.step.genStep("Phase #1: Verify flows congest full max bandwidth - 20M.")
        self.exp_bw = [3000, 6000, 6000, 5000, 20000]
        self.getFlowsBw()
        self.verifyFlowsBw()

        # Phase #2: Remove wan1, then wan0 with 10M was left, verify flows congest 10M,
        # but min%s is still calculated based on full max bw 20M
        self.step.genStep("Phase #2: Remove wan1, then wan0 with 10M was left, verify flows congest 10M, but min%s is still calculated based on full max bw 20M.")
        self.spsessions[0].execute("no system router rtr2")
        self.spsessions[0].execute("no system router rtr4")
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.exp_bw = [3000, 6000, 1000, 0, 10000]
        self.getFlowsBw()
        self.verifyFlowsBw()

        # Phase #3: Enable option 'Recalc on IF State Changes', verify flows congest 10M,
        # min% is calculated based on remaining bw 10M
        self.step.genStep("Phase #3: Enable option 'Recalc on IF State Changes', verify flows congest 10M, min% is calculated based on remaining bw 10M.")
        self.enableRecalcOnIfStateChanges()
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.exp_bw = [3000, 3000, 3000, 1000, 10000]
        self.getFlowsBw()
        self.verifyFlowsBw()

        # Phase #4: Disable option 'Recalc on IF State Changes', verify flows congest 10M,
        # min% is calculated based on full max bw 20M again.
        self.step.genStep("Phase #4: Disable option 'Recalc on IF State Changes', verify flows congest 10M, min% is calculated based on full max bw 20M again.")
        self.enableRecalcOnIfStateChanges(False)
        self.step.genInfo("Sleep 60 seconds.")
        time.sleep(60)
        self.exp_bw = [3000, 6000, 1000, 0, 10000]
        self.getFlowsBw()
        self.verifyFlowsBw()

    def restore(self):
        self.restoreOverlay()
        self.enableRecalcOnIfStateChanges(False)
        self.restoreDeployment()