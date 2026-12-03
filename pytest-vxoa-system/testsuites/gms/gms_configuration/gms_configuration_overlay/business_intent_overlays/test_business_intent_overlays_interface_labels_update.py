import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.business_intent_overlays,
    pytest.mark.test_business_intent_overlays_interface_labels_update,
    pytest.mark.sanity_test
]
class TestBusinessIntentOverlaysInterfaceLabelsUpdate(unittest.TestCase):
    """
    Verify data 'Traffic on this LAN Port' and 'Route Matched Traffic to these WAN Ports' come from page 'interface labels'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.tg = TemplateGroups()
        self.gms_menu = Menu()
        self.lb = InterfaceLabels()
        self.report = BusinessIntentOverlaysTab()
    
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
    
    def test_businessIntentOverlaysInterfaceLabelsUpdate(self):
        self.step.genStep("Add a new labels -type as 'wan' in Interfacelabel page")
        self.gms_menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
        self.name_1 = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name_1)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.name_2 = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name_2)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        self.gms_menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        inter_label_data = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)
        
        all_list = self.__wan_lan_list(inter_label_data)
        inter_lan_list = all_list[0]
        inter_wan_list = all_list[1]

        
        self.step.genStep('Open the page Business Intent Overlays directly.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        time.sleep(10)
        
        self.step.genStep("Get the list of 'Traffic on this LAN Port'.")
        self.report.be.select(ui_name=self.report.el['select def_match_traffic'], section=self.report.el['text def_match_traffic']).set(self.drive_data['match_traffic'][1])
        self.report.be.inputbox(ui_name=self.report.el['inputbox def_match_traffic'], section=self.report.el['text def_match_traffic']).click()
        overlays_lan_list_1 = self.report.be.icon(attr=self.report.el['icon match_traffic']).text
        overlays_lan_list = overlays_lan_list_1.split('\n')

        self.step.genStep("Verify the 'Traffic on this LAN Port' list on 'business Intent Overlays' come from Interfacelabel page")
        assert_equal(sorted(inter_lan_list),sorted(overlays_lan_list))
        
        self.step.genStep("Get the list of 'Route Matched Traffic to these WAN Ports'.")
        overlays_wan_list =[]
        overlays_wan_text = self.report.be.icon(attr=self.report.el['icon pri_wan_list'], section=self.report.el['text def_route_mat_tra_wan']).text
        overlays_wan_list = overlays_wan_text.split('\n')
        overlays_wan_list.remove('%s' % self.report.el['text def_primary'])
        overlays_wan_list.remove('%s' % self.report.el['text def_backup'])
        overlays_wan_list.remove('%s' % self.report.el['text def_cross_conn'])
        self.step.genInfo('overlays_wan_list===: %s.' % overlays_wan_list)
        
        self.step.genStep("Verify the 'Traffic on this LAN Port' list on 'business Intent Overlays' come from Interfacelabel page")
        assert_equal(sorted(inter_wan_list),sorted(overlays_wan_list))
        
    def tearDown(self):
        try:
            self.gms_menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            self.lb.lb_tb.delete(row = self.name_1)
            self.lb.lb_tb.delete(row = self.name_2)
            self.lb.be.button(ui_name=self.lb.el['button def_save'], section=self.lb.el['text title']).click(2)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
