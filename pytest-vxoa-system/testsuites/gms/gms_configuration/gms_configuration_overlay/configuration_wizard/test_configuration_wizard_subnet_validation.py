import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_subnet_validation
]
class TestConfigurationWizardSubnetValidation(unittest.TestCase):
    """
    sel-1291:UI Validation in Subnet page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()

    def test_ConfigurationWizardSubnetValidation(self):
        self.new_subnet = ":$/>=[\="
        self.metric = random.randint(101,255)
        self.valid =  "%s.%s.0.0/16" % (random.randint(1,126), random.randint(0,255))
        self.invlid_one = "%s.%s.0.0/" % (random.randint(1,126), random.randint(0,255))
        self.invalid_num = "%s.%s.0.0/%s" % (random.randint(1,126), random.randint(0,255),self.metric)
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'

        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_subnet['icon whole_page'],ignore_hidden=True).xpath     
        
        for i in range(2):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
        
        self.step.genStep("set the invalid data into table subnet and metric column")
        self.report.be.button(ui_name=self.report.el_subnet['button def_add'],section=get_section).click(1)
        table = self.report.tb(table =self.report.el_subnet['text def_title'])
        
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.metric})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text invalid_sub"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table subnet']: ""})
        table.set(row=1,value={self.report.el_subnet['table ls_local']: True})
        self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text sub_empty"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.new_subnet})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text invalid_sub_char"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.invlid_one})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text invalid_one"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.invalid_num})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text invalid_num"] % self.metric).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.valid})
        table.set(row=1,value={self.report.el_subnet['table subnet']: ""+ '\ue007'})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text empty_subnet"]).is_displayed())
        
        table.set(row=1,value={self.report.el_subnet['table subnet']:self.valid})
        table.set(row=1,value={self.report.el_subnet['table metric']:self.new_subnet})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text char_invalid"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table metric']:self.metric})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text invalid_metric"]).is_displayed())
        table.set(row=1,value={self.report.el_subnet['table metric']:"" + '\ue007'})
        assert_true(self.report.be.text(ui_name=self.report.el_subnet["text empty_metric"]).is_displayed())
        
        table.delete()
        self.report.be.icon(attr=self.report.el_subnet['icon close'],section=get_section).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()   
