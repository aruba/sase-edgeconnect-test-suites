import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_basic_modify
]
class TestConfigurationWizardBasicModify(unittest.TestCase):
    """
    sel-1275:Verify user can modify hostname, location, Contact etc and Apply
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
        
    def test_ConfigurationWizardBasicBasicModify(self):
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        get_org_rest =  getGmsRestSession(GmsRestURL.APPLIANCE)

        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)

        self.step.genStep("modify hostname, location, contact")
        get_section = self.report.be.icon(attr=self.report.el_appliance['icon whole_page'],ignore_hidden=True).xpath   
        org_host = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).value
        org_site_name = self.report.be.inputbox(ui_name=self.report.el_appliance["inputbox def_sitename"],section=get_section).value
        modify_host = "sles-test"
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).set(modify_host)
        self.report.be.inputbox(ui_name=self.report.el_appliance["inputbox def_sitename"],section=get_section).set(modify_host)
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_con_name'],section=get_section,num=2).set("Joydeep Nagam")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_con_email'],section=get_section,num=3).set("<redacted-email>")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_addr_1'],section=get_section,ignore_hidden=True).set("2860 De La Cruz Blvd")
        
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_city'],section=get_section,ignore_hidden=True).set("Santa Clara")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_state'],section=get_section,ignore_hidden=True).set("CA")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_zip_code'],section=get_section,ignore_hidden=True).set("95050")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_country'],section=get_section,ignore_hidden=True).set("US")
        
        for i in range(4):
            i += 1
            self.report.be.link(ui_name=self.report.el_appliance['link next'],section=get_section).click(1)
        self.report.be.link(ui_name=self.report.el_appliance['link apply'],section=get_section).click(1)
        time.sleep(25)
        self.report.be.button(ui_name=self.report.el_close['button close'],section=get_section).click(1)
        
        self.step.genStep("get the rest api")
        self.rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        ip = this_app['mgmt_addr'] 
        for data in self.rest:
            if data["ip"] == ip:
                app_id = data["id"]
                get_app = data
        
        get_rest_loc = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % app_id)
        get_group = getGmsRestSession(GmsRestURL.GMS_GROUP)
        self.step.genStep("get the result ")
        result_app =self.report.parseAppsetup(get_rest_loc,get_app,get_group)
        self.step.genInfo("result app is: %s" % result_app)
        
        self.step.genStep("reopen the configuration wizard page and get the data")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        time.sleep(5)
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        
        gms_page_data = []
        hostname= self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).value
        sitename = self.report.be.inputbox(ui_name=self.report.el_appliance["inputbox def_sitename"],section=get_section).value
        con_name = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_con_name'],section=get_section,num=2).value
        con_email = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_con_email'],section=get_section,num=3).value
        addr_1 = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_addr_1'],section=get_section,ignore_hidden=True).value
        city = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_city'],section=get_section,ignore_hidden=True).value
        state = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_state'],section=get_section,ignore_hidden=True).value
        zip_code = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_zip_code'],section=get_section,ignore_hidden=True).value
        country = self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_country'],section=get_section,ignore_hidden=True).value
        gms_page_data.append([hostname,sitename,con_name,con_email,addr_1,city,state,zip_code,country])
        
        for data in gms_page_data[0]:
            assert_true(data in result_app)

        self.step.genStep("restore it")
        self.report.be.inputbox(ui_name=self.report.el_appliance['inputbox def_hostname'],section=get_section,ignore_hidden=True).set(org_host)
        self.report.be.inputbox(ui_name=self.report.el_appliance["inputbox def_sitename"],section=get_section).set(org_site_name)
        for i in range(4):
            i += 1
            self.report.be.link(ui_name=self.report.el_appliance['link next'],section=get_section).click(1)
        self.report.be.link(ui_name=self.report.el_appliance['link apply'],section=get_section).click(1)
        time.sleep(20)
        self.report.be.button(ui_name=self.report.el_close['button close'],section=get_section).click(1)
        
        deleteGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % app_id)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


