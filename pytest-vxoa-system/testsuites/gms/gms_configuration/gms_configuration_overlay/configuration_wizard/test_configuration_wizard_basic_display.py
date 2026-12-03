import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.configuration_wizard,
    pytest.mark.test_configuration_wizard_basic_display
]
class TestConfigurationWizardBasicDisplay(unittest.TestCase):
    """
    Verify that current configurations displayed are correct
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.tree = DynaTree()
        self.report = ConfigurationWizard()
    
    def test_ConfigurationWizardBasicBasicDisplay(self):
        this_app = ApMgmGlobals.getAppliance()
        self.appliance_1 = this_app['mgmt_addr'] + ' ' + '(' + this_app['name'].upper() + ')'
        self.step.genStep("get the rest data from restapi")
        self.rest = getGmsRestSession(GmsRestURL.APPLIANCE)
        ip = this_app['mgmt_addr'] 
        for data in self.rest:
            if data["ip"] == ip:
                app_id = data["id"]
                get_app = data
        
        send_data = {"location": {"address": "2860 De La Cruz Blvd","address2": "","city": "Santa Clara","state": "CA","zipCode": "95050","country": "US"},"contact": {
                        "name": "Joydeep Nagam","email": "<redacted-email>","phoneNumber": "4089351800"}}
        
        self.step.genStep("post data into gms")
        post_rest = postGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % app_id,send_data)
        get_rest_loc = getGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % app_id)
        get_group = getGmsRestSession(GmsRestURL.GMS_GROUP)
        
        self.step.genStep("get the result after send the restapi data")
        result_app =self.report.parseAppsetup(get_rest_loc,get_app,get_group)
        self.step.genInfo("result app is: %s" % result_app)
        
        self.step.genStep("select one appliance")
        self.tree.select(self.appliance_1)
        
        self.step.genStep("open the configuration wizard and click continue to open the basic configuration page")
        self.menu.open(self.menu.el['link configuration'],self.menu.el['link tabs_configuration_wizard'])
        self.report.be.button(ui_name=self.report.el['button def_continue'],section=self.report.be.icon(attr=self.report.el['icon whole_page']).xpath).click(1)
        time.sleep(25)
        
        get_els = self.report.be.el['gms_configuration_wizard_step_1']
        get_section = self.report.be.icon(attr=get_els['icon whole_page'],ignore_hidden=True).xpath    
        gms_page_data = []
        hostname = self.report.be.inputbox(ui_name=get_els['inputbox def_hostname'],section=get_section,ignore_hidden=True).value
        group_name = "".join(self.report.be.select(ui_name=get_els['select def_group'],section=get_section,ignore_hidden=True).options)
        site_name = self.report.be.inputbox(ui_name=get_els["inputbox def_sitename"],section=get_section).value
        if site_name == "":
            get_site_name = None
        else:
            get_site_name = site_name
        hub_name = self.report.be.radiobutton(ui_name=get_els['radiobutton def_not_hub'],section=get_section,ignore_hidden=True).value
        if hub_name == True:
            get_hub = "Not a hub"
        else:
            get_hub = "Hub"
        
        con_name = self.report.be.inputbox(ui_name=get_els['inputbox def_con_name'],section=get_section,num=2).value
        con_email = self.report.be.inputbox(ui_name=get_els['inputbox def_con_email'],section=get_section,num=3).value
        sel_num = self.report.be.inputbox(ui_name=get_els['inputbox def_serial_num'],section=get_section,num=4).value
        loc_add_1 = self.report.be.inputbox(ui_name=get_els['inputbox def_addr_1'],section=get_section,ignore_hidden=True).value
        loc_add_2 = self.report.be.inputbox(ui_name=get_els['inputbox def_addr_2'],section=get_section,num=2).value
        city = self.report.be.inputbox(ui_name=get_els['inputbox def_city'],section=get_section,ignore_hidden=True).value
        state =self.report.be.inputbox(ui_name=get_els['inputbox def_state'],section=get_section,ignore_hidden=True).value
        zip_code = self.report.be.inputbox(ui_name=get_els['inputbox def_zip_code'],section=get_section,ignore_hidden=True).value
        country = self.report.be.inputbox(ui_name=get_els['inputbox def_country'],section=get_section,ignore_hidden=True).value
        gms_page_data.append([hostname,group_name,get_site_name,get_hub,con_name,con_email,sel_num,loc_add_1,loc_add_2,city,state,zip_code,country])
        assert_equal(sorted(result_app),sorted(gms_page_data[0]))
        
        self.step.genStep("restore it")
        deleteGmsRestSession(GmsRestURL.APPLIANCE_EXTRAINFOR_NEPK % app_id)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
