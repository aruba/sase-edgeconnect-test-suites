import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_Inboundwanqosshaper,
    pytest.mark.TestMultipleShaperDeleteAShaper
]
class TestMultipleShaperDeleteAShaper(TestCase):
    """
    vxoa-3347:Multiple shaper configuration - delete a shaper - 4 port Inline router mode
    Delete a shaper from webUI, verify in the CLI.
    author: jhuang
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.wan_names = ['lan0','wan0','wan1']
        self.delete_sp = self.wan_names[random.randint(0,2)]

    def test_MultipleShaperDeleteAShaper(self):
        self.step.genStep("Configure Shaper Inbound Start.")
        # config wan and 4 additional shappers,lan0 and lan1, wan0 and wan1
        for name in self.wan_names:
            # Enable shaper
            response = self.spsession.execute('shaper inbound %s enable' % name)
            self.step.genStep('Config shaper with: %s' % response)
        # Delete a shaper
        response = self.spsession.execute('no shaper inbound %s' % self.delete_sp)
        self.step.genStep('Delete shaper with: %s' % response)
        # Get shaper configured by cli
        response = self.spsession.execute('show shaper configured')
        self.step.genStep('Get shaper config with: %s' % response)
        # Verify deleted shaper should NOT display in the show shaper configured
        dsp  = 'inbound %s shaper' % self.delete_sp
        self.step.genStep("Verify '%s' should NOT display in the output of 'show shaper configured'" % dsp)
        assert_true(dsp not in response)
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