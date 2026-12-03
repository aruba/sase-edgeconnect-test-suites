import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_interface_labels_cancel_work
]
class TestInterfaceLabelsCancelwork(unittest.TestCase):
    """
    Verify Interface Labels page, verify cancel work ,data restore after delete data
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
    
    def test_interfacelabels_cancel_work(self):
        self.step.genStep("enter and add a new labels -type as 'wan' in interfacelabel page")
        self.name = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(3)
        
        self.step.genStep("compare with restapi and ui, make sure it is the same")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        ui_report = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        rest_enter_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        rest_api = self.lb.parseRest(rest_enter_data)
        assert_true([self.drive_data['typename'][1],self.name] in rest_api)
        self.step.genInfo('UI data: %s, Rest data: %s.' % (ui_report,rest_api))
        assert_true(assertRecordsEqual(ui_report,rest_api))
        
        self.step.genStep("delete the new added new labels, then click save")
        self.lb.lb_tb.delete(row = self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        self.lb.be.text(ui_name=self.lb.el['text sub_title'],section=self.lb.be.icon(attr=self.lb.el['icon confirm_dialog'])).is_displayed()

        self.step.genInfo("click cancel")
        self.lb.be.button(ui_name=self.lb.el['button sub_cancel'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
        self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)
        
        self.step.genStep("reopen the page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
        self.step.genStep("compare again with the restapi")
        self.report =  self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        enter_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        self.restdata = self.lb.parseRest(enter_data)
        assert_true([self.drive_data['typename'][1],self.name] in self.restdata)
        
        self.step.genInfo('UI data: %s, Rest data: %s.' % (self.report,self.restdata))
        assert_true(assertRecordsEqual(self.report,self.restdata))
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the testing data")
            self.lb.lb_tb.delete(row = self.name)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click()
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
