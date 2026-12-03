import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestMultipleShaperDifferentGlobalMaxBandwidth
]
class TestMultipleShaperDifferentGlobalMaxBandwidth(TestCase):
    """
    vxoa-3335:Multiple shaper configuration - with different global max-bandwidth - 4 port Inline router mode
    Modify different shapers with different global max-bandwidth settings, verify the 3 have unique settings in cli
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wan_names = ['lan0','wan0','wan1']
        # Get system max bandwidth
        self.maxBW = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW'])
        # Get three random values from range(1,self.maxBW)
        #self.max_bw = random.sample(list(range(1, self.maxBW)), 3)
        self.max_bw = random.sample(range(1, self.maxBW), 3)

    def test_MultipleShaperDifferentGlobalMaxBandwidth(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        # config wan and 4 additional shappers,lan0 wan0 and wan1
        for i,name in enumerate(self.wan_names):
            # Enable wan
            response = self.spsession.execute('shaper inbound %s enable' % name)
            self.step.genStep('Config %s with: %s' % (name, response))
            # Set max-bandwidth
            response = self.spsession.execute('shaper inbound %s max-bandwidth %s' % (name, self.max_bw[i]))
            self.step.genStep('Config %s with: %s' % (name, response))
        # Get current wan config
        inbound_shapers = applianceGet(RestURL.SHAPERS_INBOUND)
        self.step.genStep("Get inbound shapers config by REST: %s" % inbound_shapers)
        # Verify max-bandwidth are different
        maxBandwidth = []
        for i, name in enumerate(self.wan_names):
            maxBandwidth.append(inbound_shapers[name]['max_bw'])
        self.step.genStep('%s max bandwidth Set: %s, Get: %s' % (self.wan_names,self.max_bw, maxBandwidth))
        assert_equal(self.max_bw, maxBandwidth)
        self.step.genStep("Configure Shaper Inbound End.")

    def tearDown(self):
        try:
            self.step.genStep('Restore Shaper Inbound Config.')
            for name in self.wan_names:
                # restore shaper inbound config to default
                self.step.genStep('No shaper inbound %s by default' % name)
                self.spsession.execute('no shaper inbound %s' % name)
                self.spsession.execute("write memory")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass