import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configurationwizard,
    pytest.mark.test_configurationwizard_rcmd_data
]
class TestConfigurationwizardRecommendedData(unittest.TestCase):
    """
    sel-1268:Verify the Labels, Overlays, Templates and DHCP Pool are correct in 'Recommended Configuration'
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()
        
    def test_ConfigurationwizardRecommendedData(self):
        self.step.genStep("Get Labels")
        self.gmsrest = GmsRest()
        wan_labels = list(self.gmsrest.getWANLabels().keys())
        lan_labels = list(self.gmsrest.getLANLabels().keys())
        self.step.genStep("Add an overlay")
        olname = genRandomChar('alphabet', 8)
        self.gmsrest.addOverlay({'name':olname})
        self.step.genStep("Add a template group")
        self.tg = tg = TemplateGroups()
        self.menu.open(tg.menu_nav[0],tg.menu_nav[1])
        tgname = genRandomChar("alphabet", 8)
        tg.addTempGroup(tgname)
        self.step.genStep("Select one appliance in tree")
        tree = DynaTree()
        apps = tree.getAppliances()
        tree.select(apps[0])
        self.step.genStep("Open Configuration Wizard menu")
        report = ConfigurationWizard()
        self.menu.open(report.menu_nav[0],report.menu_nav[1])
        time.sleep(5)
        self.step.genStep("Verify labels")
        wan_text = report.be.icon(attr=report.el['icon wan_labels']).text
        for lb in wan_labels:
            assert_true(lb in wan_text)
        lan_text = report.be.icon(attr=report.el['icon lan_labels']).text
        for lb in lan_labels:
            assert_true(lb in lan_text)
        self.step.genStep("Verify overlay")
        ol_text = report.be.icon(attr=report.el['icon ol_list']).text
        assert_true(olname in ol_text)
        self.step.genStep("Verify template group")
        tg_text = report.be.icon(attr=report.el['icon tg_list']).text
        assert_true(tgname in tg_text)
        report.be.icon(attr=report.el['icon close'],section=report.be.icon(attr=report.el['icon whole_page'],ignore_hidden=True).xpath).click()

    def tearDown(self):
        try:
            self.gmsrest.delOverlays()
            self.menu.open(self.tg.menu_nav[0],self.tg.menu_nav[1])
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
