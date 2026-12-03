import pytest
from api.common.gms_dependency import *
from api.common.globals import ApMgmGlobals
import appliancehelper

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_aa_template_groups_saasopt_register
]
class TestAATemplateGroupssaasoptRegister(unittest.TestCase):
    """
    Before run template-saasopt cases, it should register the license key and portal
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        
    def test_aa_template_groups_saasopt_register(self):

        self.step.genStep("before run saasopt script, in appliance we run registered process for license key and portal")

        self.spa = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spb = ApplianceSession(ApMgmGlobals.getOtherAppliance())
        
        appliancehelper.set_portal_bindings(self.spa)
        appliancehelper.set_portal_bindings(self.spb)

    def tearDown(self):
        pass
