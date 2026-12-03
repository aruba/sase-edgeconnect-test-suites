import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_without_changing_setting
]
class TestGettingStartedWizardWithoutChangingSetting(unittest.TestCase):
    """
    Verify the GMS dose not reboot without changing settings in the 'Getting Started Wizard'
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        menu = Menu()
        menu.open(menu.el['link gms_administration'],menu.el['link ga_getting_started_wizard'])
        
    def test_gettingStartedWizardWithoutChangingSetting(self):
        self.gsw = GettingStartedWizard()
        time.sleep(3)
        self.step.genStep("Apply settings without any changing.")
        elements = self.gsw.be.el['gms_getting_started_wizard']
        for i in range(4):
            self.gsw.be.link(ui_name=elements['link next'],section=self.gsw.be.icon(attr=elements['icon wizcontainer']).xpath).click(2)
        self.gsw.be.link(ui_name=elements['link apply']).click(5)
        gms_uptime = Login().getbriefInfo()['Uptime']
        self.step.genInfo("GMS Uptime is: %s." % gms_uptime)
        assert_false(compare_uptime('0s', gms_uptime, 60))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
