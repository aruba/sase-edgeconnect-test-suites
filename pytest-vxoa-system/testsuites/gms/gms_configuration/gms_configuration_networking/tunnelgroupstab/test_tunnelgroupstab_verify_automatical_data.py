import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_automatical_data
]
class TestTunnelGroupstabVerifyAutomaticalData(unittest.TestCase):
    """
    Verify Only connect these labels data under Tunnel Groups page from page 'interface labels'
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
        
    def __wan_lan_list(self, inter_label_data):
        all_list = []
        inter_lan_list = []
        inter_wan_list = []
        for i in range(0, len(inter_label_data)):
            if inter_label_data[i][0] == self.drive_data['typename'][0]:
                inter_lan_list.append(inter_label_data[i][1])
            else:
                inter_wan_list.append(inter_label_data[i][1])
        all_list=[inter_lan_list,inter_wan_list]
        return all_list
        
    def add_tunnel(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())
        
    def test_TunnelGroupstab_Verify_Automatical_Data(self):
        self.step.genStep("Add a new labels -type as 'wan' in Interfacelabel page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
        self.name_1 = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name_1)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.name_2 = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name_2)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        inter_label_data = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)
        
        all_list = self.__wan_lan_list(inter_label_data)
        inter_lan_list = all_list[0]
        inter_wan_list = all_list[1]
        
        self.step.genStep("open tunnel group and get the data under 'only connect these labels'")
        
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.report.deltunnel()
        self.add_tunnel()
        
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label'],section=self.report.el['section interface'],num = 2).click(1)
        label_list = self.report.be.icon(attr=self.report.el['icon interface_label'],ignore_hidden =True,attr_partial=False).text
        label_list_name = label_list.split('\n')
        self.step.genInfo("label_list_name is %s" %label_list_name)
        
        self.step.genStep("Verify the 'only connect these labels' list on 'tunnel group page' come from Interfacelabel page")
        assert_equal(sorted(inter_wan_list),sorted(label_list_name))
        
    def tearDown(self):
        try:
            self.report.deltunnel()
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            self.lb.lb_tb.delete(row = self.name_1)
            self.lb.lb_tb.delete(row = self.name_2)
            self.lb.be.button(ui_name=self.lb.el['button def_save'], section=self.lb.el['text title']).click(2)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

