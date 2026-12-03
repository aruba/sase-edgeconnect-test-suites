import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestMultipleShaperDifferentAccuracy
]
class TestMultipleShaperDifferentAccuracy(TestCase):
    """
    vxoa-3346:Multiple shaper configuration - with different accuracy setting - 4 port Inline router mode
    Set different accuracy value for 3 shapers, verify in the cli.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wan_names = ['lan0','wan0','wan1']
        self.accuracy = random.sample(list(range(0,1000000)),3)

    def test_MultipleShaperDifferentAccuracy(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        # config wan and 4 additional shappers,lan0 and lan1, wan0 and wan1
        for i,name in enumerate(self.wan_names):
            # Enable shaper
            response = self.spsession.execute('shaper inbound %s enable' % name)
            self.step.genStep('Config %s with: %s' % (name, response))

            # Get shaper accuracy
            self.step.genStep("Get inbound shapers %s config by REST" % name)
            shaper = applianceGet(RestURL.SHAPERS_INBOUND + '/%s' % name)
            shaper['accuracy'] = self.accuracy[i]

            appliancePost(RestURL.SHAPERS_INBOUND + '/%s' % name, shaper)

            # Get shaper accuracy
            self.step.genStep("Get inbound shapers %s config by REST" % name)
            ac = applianceGet(RestURL.SHAPERS_INBOUND + '/%s' % name)['accuracy']
            # Verify accuracy is the one you just set
            self.step.genStep('%s accuracy Set: %s, Get: %s' % (name, self.accuracy[i], ac))
            assert_equal(self.accuracy[i], ac)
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