import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_labels_not_deleted
]
class TestTunnelGroupstabVerifyLabelsNotDeleted(unittest.TestCase):
    """
    :Verify used interfaces by tunnel groups cannot be deleted in "interface labels" page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.lb = InterfaceLabels()
        self.name = genRandomChar('alphabet', 8)
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
    def __wan_lan_list(self, inter_label_data):
        self.inter_lan_list = []
        self.inter_wan_list = []
        for i in range(0, len(inter_label_data)):
            if inter_label_data[i][0] == self.drive_data['typename'][0]:
                self.inter_lan_list.append(inter_label_data[i][1])
            else:
                self.inter_wan_list.append(inter_label_data[i][1])

    def add_tunnel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        
    def test_TunnelGroupstab_Verify_Labels_Not_Deleted(self):
        
        self.step.genStep("add a new label")
        self.addname = genRandomChar('alphabet', 8)
        self.wan_add = genRandomChar('alphabet', 10)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.select(ui_name=self.lb.el['select type']).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label']).set(self.wan_add)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(5)
        
        self.step.genStep("Get the list of 'Route Matched Traffic to these WAN Ports' in Interfacelabel page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        inter_label_data = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        self.__wan_lan_list(inter_label_data)  
        
        f = random.choice(self.inter_wan_list)
        self.lb.be.button(ui_name=self.lb.el['button ui_close'], section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).click(1)
        
        self.step.genStep("open tunnel group and select the data under 'only connect these labels'")
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.report.deltunnel()
        self.add_tunnel()
    
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        self.report.be.checkbox(ui_name=f, section=self.report.be.icon(attr=self.report.el['icon interface_label'],ignore_hidden =True,attr_partial=False).xpath).set(True)
        self.inter_wan_list.remove(f)
        g = random.choice(self.inter_wan_list)
        self.report.be.checkbox(ui_name=f, section=self.report.be.icon(attr=self.report.el['icon interface_label'],ignore_hidden =True,attr_partial=False).xpath).set(True)
        
        self.report.be.button(ui_name=self.report.el['button save'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(5)

        self.step.genStep("reopen the interface labels and check the page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
        assert_true(self.lb.be.text(ui_name=self.lb.el['text del_msg'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'],ignore_hidden=True).xpath).is_displayed())
        assert_true(self.lb.el['icon tb_close'] not in self.lb.lb_tb.select(row = f,column=self.lb.el['table label'],click = 1)['loc'].get_attribute('class'))
        assert_true(self.lb.el['icon tb_close'] not in self.lb.lb_tb.select(row = g,column=self.lb.el['table label'],click = 1)['loc'].get_attribute('class'))
        
        self.lb.be.button(ui_name=self.lb.el['button ui_close'],section=self.lb.be.icon(attr=self.lb.el['icon last_close'],ignore_hidden=True).xpath).click(1)
        
    def tearDown(self):
        try:
            self.report.deltunnel()
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            time.sleep(1)
            self.lb.lb_tb.delete(row = self.addname)
            self.lb.lb_tb.delete(row = self.wan_add)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon save_dialog'],ignore_hidden = True).xpath).click(2)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
