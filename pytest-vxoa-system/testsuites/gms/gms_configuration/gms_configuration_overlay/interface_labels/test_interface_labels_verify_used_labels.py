import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_interfaceLabels_verify_used_labels
]
class TestInterfaceLabelsverifyusedlabels(unittest.TestCase):
    """
    Verify used labels canot be deleted after in business intent overlays used them.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.lb = InterfaceLabels()
        self.report = BusinessIntentOverlaysTab()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
    def test_interfacelabels_verify_used_labels(self):
        self.step.genStep("add a new label")
        self.lan_add = genRandomChar('alphabet', 8)
        self.wan_add = genRandomChar('alphabet', 10)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.lan_add)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.wan_add)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click()
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click()
        self.lb.waitWaitingDialogInvisiable()
        
        self.step.genStep("open business intent overlays page and run")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.step.genStep("add a new overlay")
        time.sleep(1)
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.report.el['text def_overly_name'], axes="following-sibling").click()
        self.bt_name = genRandomChar('alphabet', 10)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(self.bt_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'],section=self.report.el['text text_create_overlay']).click()
            
        self.step.genStep("Get the list of 'Route Matched Traffic to these WAN Ports' in Interfacelabel page")
        rest_data_interface = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        inter_wan_list =[]
        for key in list(rest_data_interface['wan'].keys()):
             if rest_data_interface['wan'][key]['active'] == True:
                 inter_wan_list.append(key)
        
        self.step.genStep("Select one value for the 'Primary' and 'backup'")
        wan_id_primary = random.choice(inter_wan_list)
        wan_name_primary = rest_data_interface["wan"][wan_id_primary]["name"]
        self.report.be.checkbox(ui_name=wan_name_primary, section=self.report.el['text def_primary']).set(True)
        
        inter_wan_list.remove(wan_id_primary)
        wan_id_backup = random.choice(inter_wan_list)
        wan_name_backup = rest_data_interface["wan"][wan_id_backup]["name"]
        self.report.be.checkbox(ui_name=wan_name_backup, section=self.report.el['text def_backup']).set(True)
        
        self.step.genStep("Select the 'Traffic on this LAN Port'")
        self.report.be.select(ui_name=self.report.el['select def_match_traffic'], section=self.report.el['text def_match_traffic']).set(self.drive_data['match_traffic'][1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')
        lan_ui = random.choice(overlays_lan_list)
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).set(lan_ui)
        time.sleep(2)

        save_btn = self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'])
        save_btn.loc.location_once_scrolled_into_view
        save_btn.click()
        self.report.waitWaitingDialogInvisiable()
    
        self.step.genStep("reopen the interface labels and check the page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        time.sleep(3)
        assert_true(self.lb.el['icon tb_close'] not in self.lb.lb_tb.select(row = wan_name_primary,column=self.lb.el['table label'],click=None)['loc'].get_attribute('class'))
        assert_true(self.lb.el['icon tb_close'] not in self.lb.lb_tb.select(row = wan_name_backup,column=self.lb.el['table label'],click=None)['loc'].get_attribute('class'))        
        assert_true(self.lb.el['icon tb_close'] not in self.lb.lb_tb.select(row = lan_ui,column=self.lb.el['table label'],click=None)['loc'].get_attribute('class'))
        self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(2)
        
    def tearDown(self):
        try:
            self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
            self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['text def_overly_name']).click()
            self.report.be.button(ui_name=self.report.el['button delete'], section=self.report.el['text con_overlay_dele']).click()
            self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click()
            time.sleep(1)
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            time.sleep(1)
            self.lb.lb_tb.delete(row = self.lan_add)
            self.lb.lb_tb.delete(row = self.wan_add)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click()
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
