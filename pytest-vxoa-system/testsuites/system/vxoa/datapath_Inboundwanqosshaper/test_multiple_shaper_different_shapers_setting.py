import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestMultipleShaperDifferentSettings
]
class TestMultipleShaperDifferentSettings(TestCase):
    """
    vxoa-3334:Multiple shaper configuration - different shapers setting - 4 port Inline router mode
    make different shapers settings, verify settings take effect.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wan_names = ['lan0','wan0','wan1']
        # Get system max bandwidth
        self.maxBW = int(applianceGet(RestURL.DEPLOYMENT)['sysConfig']['maxBW'])
        # Get three random values from range(1,self.maxBW)
        self.max_bw = random.sample((range(1, self.maxBW)),3)

    def test_MultipleShaperDifferentSettings(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        # config wan and 4 additional shappers,lan0 and lan1, wan0 and wan1
        for i,name in enumerate(self.wan_names):
            # Enable wan
            response = self.spsession.execute('shaper inbound %s enable' % name)
            self.step.genStep('Config %s with: %s' % (name, response))
            # Set max-bandwidth
            response = self.spsession.execute('shaper inbound %s max-bandwidth %s' % (name, self.max_bw[i]))
            self.step.genStep('Config %s with: %s' % (name, response))
            # Get current wan config
            self.step.genStep("Get inbound shapers %s config by REST" % name)
            wan_config = applianceGet(RestURL.SHAPERS_INBOUND + '/%s' % name)
            self.step.genStep('Current %s config: %s' % (name,wan_config))
            # Verify wan max-bandwidth is the one you just set
            self.step.genStep('%s max bandwidth Set: %s, Get: %s' % (name, self.max_bw[i], wan_config['max_bw']))
            assert_equal(wan_config['max_bw'],self.max_bw[i])
            """
            SYSTEST2-VXA (config) # interface pass-through max-bandwidth 2000

            WARNING: Tunnel Max Bandwidth 2000 exceeds configured System Bandwidth.
                     Setting Tunnel Max Bandwidth to System Bandwidth of 1000 instead.

            It seems the interface pass-through max bandwidth is depended on configured System Bandwidth.
                    0 <= pass-through max bandwidth <= System Bandwidth (check Total Outbound/Inbound in Deployment)
            """
            # Set pass through max-bandwidth
            response = self.spsession.execute('interface pass-through max-bandwidth %s' % self.max_bw[i])
            self.step.genStep('Set interface pass-through max-bandwidth with: %s' % response)
            # Verify pass through max bandwidth
            response = self.spsession.execute('show running-config')
            exp_line = 'interface pass-through max-bandwidth %s' % self.max_bw[i]
            self.step.genStep("Verify '%s' in show running-config" % exp_line)
            assert_true(exp_line in response)
        self.step.genStep("Configure Shaper Inbound End.")

    def tearDown(self):
        try:
            self.step.genStep('Restore Shaper Inbound Config.')
            for name in self.wan_names:
                # restore shaper inbound config to default
                self.step.genStep('No shaper inbound %s by default' % name)
                self.spsession.execute('no shaper inbound %s' % name)
            # Reset shaper outbound wan max bandwidth to default maxBW
            self.spsession.execute('shaper outbound wan max-bandwidth %s' % self.maxBW)
            # Reset pass through config to default max bandwidth
            self.spsession.execute('interface pass-through max-bandwidth %s' % self.maxBW)
            self.spsession.execute("write memory")
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            pass