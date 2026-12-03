import pytest
from api.common.gms_dependency import *
import session

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_summary_fail
]
class TestConfigurationWizardSummaryFail(unittest.TestCase):
    """
    sel-1298:Verify the summary page status when all the steps are applied fail
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
        self.new_subnet = "%s.%s.0.0/16" % (random.randint(1,126), random.randint(0,255))
        self.metric = str(random.randint(1,100))
        
    def test_ConfigurationWizardSummaryFail(self):
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_close['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(2):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
        time.sleep(5)
     
        self.step.genStep("add data under subnet table and apply it")
        self.report.be.button(ui_name=self.report.el_subnet['button def_add'],section=get_section).click(1)
        table = self.report.tb(table =self.report.el_subnet['text def_title'])
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.new_subnet, self.report.el_subnet['table metric']:self.metric})
        self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)

        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
        self.spsession.execute("write memory")
        self.spsession.execute("reboot")
        time.sleep(15)
        
        self.report.be.link(ui_name=self.report.el_overlay['link apply'],section=get_section).click(1)
        time.sleep(10)
        assert_true("Failed" in self.report.be.icon(attr=self.report.el_close['icon add_subnet'],ignore_hidden=True).text)
        self.report.be.icon(attr=self.report.el_close['icon close'],section=get_section).click(1)

    def tearDown(self):
        try:
            session.waitForAppliancesToReboot([self.spsession])
            self.spsession.close()
            time.sleep(60)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
