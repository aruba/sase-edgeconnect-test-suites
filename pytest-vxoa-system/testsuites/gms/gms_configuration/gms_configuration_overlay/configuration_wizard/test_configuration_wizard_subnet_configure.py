import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_subnet_configure
]
class TestConfigurationWizardSubnetConfigure(unittest.TestCase):
    """
    sel-1289:Verify that subnet configuration displayed is same as on appliance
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

    def test_ConfigurationWizardSubnetConfigure(self):
        self.step.genStep("set the cli in appliance to make subnet configuration")
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.spsession = ApplianceSession(this_app)
        self.spsession.execute("subnet %s advertize enable" % self.new_subnet)
        
        self.step.genStep("get the rest api from appliance")
        app_result =self.report.parseSubnet(applianceGet(RestURL.SUBNETS_ALL, other_app = 'no'))
        self.step.genInfo("subnet is %s" % app_result)

        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        get_section = self.report.be.icon(attr=self.report.el_subnet['icon whole_page'],ignore_hidden=True).xpath     
     
        for i in range(2):
            self.report.be.link(ui_name=self.report.el_subnet['link next'],section=get_section).click(1)
            
        table = self.report.tb(table =self.report.el_subnet['text def_title'])
        gms_result = table.data(columns=[self.report.el_subnet['table subnet'],self.report.el_subnet['table metric'],self.report.el_subnet['table ls_local'],self.report.el_subnet['table adv_peer'],self.report.el_subnet['table exclude']])
        self.report.be.icon(attr=self.report.el_subnet['icon close'],section=get_section).click(1)

        self.step.genStep("get the data from gms-subnet page")
        self.rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        ip = this_app['mgmt_addr'] 
        for data in self.rest:
            if data["ip"] == ip:
                app_id = data["id"]
                get_app = data
                
        rest_gms_data = self.report.parseSubnet(getGmsRestSession(GmsRestURL.SUBNETS_TRUE % app_id))
        self.step.genInfo("rest data is : %s" % rest_gms_data)
        assert_equal(sorted(gms_result),sorted(app_result))
        assert_equal(sorted(rest_gms_data),sorted(gms_result))
        
    def tearDown(self):
        try:
            self.step.genStep("restore them")
            self.spsession.execute("no subnet %s" % self.new_subnet)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
