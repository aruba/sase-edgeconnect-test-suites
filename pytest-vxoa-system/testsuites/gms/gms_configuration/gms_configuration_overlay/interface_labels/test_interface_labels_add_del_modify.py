import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_add_del_modify
]
class TestInterfaceLabelsAddDelmodify(unittest.TestCase):
    """
    Verify Interface Labels page, add and delete, modify labels
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])

    def test_interfacelabels_add_del_modify(self):
        self.step.genStep("enter and add a new labels -type as 'wan' in interfacelabel page")
        self.name = genRandomChar('alphabet', 8)
        self.ch_name = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(3)
        
        self.step.genStep("compare with restapi and ui, make sure it is the same")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        ui_report = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        rest_enter_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        rest_api = self.lb.parseRest(rest_enter_data)
        assert_true([self.drive_data['typename'][1],self.name] in rest_api)
        self.step.genInfo('UI data: %s, Rest data: %s.' % (ui_report,rest_api))
        assert_true(assertRecordsEqual(ui_report,rest_api))

        self.lb.lb_tb.delete(row=self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(1)
        
        self.lb.be.text(ui_name=self.lb.el['text sub_title'],section=self.lb.be.icon(attr=self.lb.el['icon confirm_dialog'])).is_displayed()
        self.con_imp = self.lb.el['text confirm_imp']
        assert_equal(self.lb.be.icon(attr=self.lb.el['icon del_msg']).text,self.con_imp)
        
        self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(3)
        
        self.step.genStep("compare again with the restapi")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.report =  self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        enter_again = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.restdata = self.lb.parseRest(enter_again)
        assert_false([self.drive_data['typename'][1],self.name] in self.restdata)
        
        self.step.genInfo('UI data: %s, Rest data: %s.' % (self.report,self.restdata))
        assert_true(assertRecordsEqual(self.report,self.restdata))

        self.step.genStep("add a new one and modify name")
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close'],ignore_hidden=True).xpath).click(2)
        
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        rest_add_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        api_add_rest = self.lb.parseRest(rest_add_data)
        assert_true([self.drive_data['typename'][0],self.name] in api_add_rest)
        
        self.lb.lb_tb.set(row =self.name,value ={self.lb.el['table label']:self.ch_name})
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close'],ignore_hidden=True).xpath).click(2)
        
        modify_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        modify_api = self.lb.parseRest(modify_data)
        assert_true([self.drive_data['typename'][0],self.ch_name] in modify_api)
        
    def tearDown(self):
        try:
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            time.sleep(10)
            self.lb.lb_tb.delete(row = self.ch_name)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(1)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
        
