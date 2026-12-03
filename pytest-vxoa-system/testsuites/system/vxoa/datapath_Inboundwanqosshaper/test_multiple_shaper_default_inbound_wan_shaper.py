import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestMultipleShaperDefaultInboundWanShaper
]
class TestMultipleShaperDefaultInboundWanShaper(TestCase):
    """
    vxoa-3333:Multiple shaper configuration - default inbound wan shaper - 4 port Inline router mode
    Modify the default inbound wan shaper settings, Add 4 additional shappers,lan0 and lan1, wan0 and wan1, apply,
    verify with cli show shaper they have wan settings
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wan_names = ['wan','lan0','lan1','wan0','wan1']
        self.tc = random.randint(1,4)
        self.priority = random.randint(1,10)
        self.min_bw = random.randint(0,100)
        self.excess =  random.randint(1, 10000)
        self.max_bw = random.randint(0, 100)
        self.max_wait = random.randint(1, 1000000)

    def test_MultipleShaperDefaultInboundWanShaper(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        # config wan and 4 additional shappers,lan0 and lan1, wan0 and wan1
        for name in self.wan_names:
            response = self.spsession.execute('shaper inbound %s enable' % name)
            self.step.genStep('Config %s with Response: %s' % (name, response))
            if name=='wan':
                # Config wan traffic class
                self.step.genStep('Config %s traffic class %s' % (name,self.tc))
                self.spsession.execute('shaper inbound wan traffic-class %s priority %s' % (self.tc,self.priority))
                self.spsession.execute('shaper inbound wan traffic-class %s min-bandwidth %s' % (self.tc,self.min_bw))
                self.spsession.execute('shaper inbound wan traffic-class %s excess-weight %s' % (self.tc, self.excess))
                self.spsession.execute('shaper inbound wan traffic-class %s max-bandwidth %s' % (self.tc, self.max_bw))
                self.spsession.execute('shaper inbound wan traffic-class %s max-wait %s' % (self.tc, self.max_wait))
                # Get current wan config
                self.step.genStep("Get inbound shapers %s config by REST" % name)
                wan_config = applianceGet(RestURL.SHAPERS_INBOUND + '/%s' % name)
                self.step.genStep('Current %s config: %s' % (name, wan_config))
                # Verify wan traffic class settings are those you just set
                traffic_class = wan_config['traffic-class'][str(self.tc)]
                self.step.genStep('%s traffic class %s: %s' % (name, self.tc, traffic_class))
                assert_equal(traffic_class['priority'],self.priority)
                assert_equal(traffic_class['min_bw'],self.min_bw)
                assert_equal(traffic_class['excess'],self.excess)
                assert_equal(traffic_class['max_bw'],self.max_bw)
                assert_equal(traffic_class['max_wait'],self.max_wait)
        # Verify 4 added shapers should be shown in the shaper drop-down list.
        self.step.genStep("Get inbound shapers config by REST")
        inbound_shapers = applianceGet(RestURL.SHAPERS_INBOUND)
        self.step.genStep("Available inbound shapers: %s" % inbound_shapers)
        for name in self.wan_names:
            self.step.genStep('%s should be in available inbound shapers' % name)
            assert_true(name in inbound_shapers)
            # Verify with cli show shaper they have wan settings
            #traffic_class = inbound_shapers[name]['traffic-class'][str(self.tc)]
            #self.step.genStep('Traffic class %s Config: %s' % (self.tc, traffic_class))
            #assert_equal(traffic_class['priority'], self.priority)
            #assert_equal(traffic_class['min_bw'], self.min_bw)
            #assert_equal(traffic_class['excess'], self.excess)
            #assert_equal(traffic_class['max_bw'], self.max_bw)
            #assert_equal(traffic_class['max_wait'], self.max_wait)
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