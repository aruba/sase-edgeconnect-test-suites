import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_exist_under_alarm
]
class TestTunnelGroupstabVerifyExistUnderAlarm(unittest.TestCase):
    """
    Verify tunnel group name will exist under alarm page when didnot choose interfaces
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.alarm = AlarmTab()
        self.tree = DynaTree()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        
    def add_tunnel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())

    def test_TunnelGroupstab_Verify_Exist_Under_Alarm(self):
        self.step.genStep("before begin to delete the tunnel group if it has")
        self.report.deltunnel()
        self.add_tunnel()
        
        self.step.genStep("select hub&spoke, click add and then choose one app")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_hub'],section=self.report.el['section topology'],num =2).click(1)
        self.report.be.link(ui_name=self.report.el['link def_add'],section=self.report.el['section hub_add']).click(2)
        
        assert_true(self.report.be.text(ui_name=self.report.el['text set_app_as_hub'],section=self.report.el['section add_profile']).is_displayed())
        row = len(self.report.tb.data())
        app_ch = random.choice(list(range(row))) + 1
        self.report.tb.set(row=app_ch,value = {self.report.el['table hub']:True})
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon edit_check'],ignore_hidden=True).xpath).click(1)
        hub_info = self.report.be.icon(attr=self.report.el['icon input_hub']).text
        app_add_name = hub_info.split('\n')
        self.step.genInfo("checkbox data: %s" %app_add_name)
        for namedata in app_add_name:
            self.report.be.checkbox(ui_name=namedata,section=self.report.be.icon(attr=self.report.el['icon input_hub'],ignore_hidden=True).xpath).set(True)

        self.step.genStep("choose only connect these labels")

        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(5)

        self.step.genStep("open alarm page and check the element")
        self.menu.open(self.alarm.menu_nav[0],self.alarm.menu_nav[1])
        time.sleep(10)
        
        self.step.genStep("click Orchestrator ")
        self.alarm.be.button(ui_name=self.alarm.el['button def_all']).click(1)
        
        self.step.genStep("get the data in alarm disscription and then compare")
        get_data = self.alarm.tb.data(columns=self.alarm.el['table all_description'])
        real_data = self.report.el['text fail_show'] % (self.name)
        
        assert_true([real_data] in get_data)

    def tearDown(self):
        try:
            tabnav = TabNav()
            tabnav.switch(self.report.menu_nav[1])
            self.report.deltunnel()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
