import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_validation_add_modify
]
class TestInterfaceLabelsvalidationaddmodify(unittest.TestCase):
    """
    Validation Interface Labels page for adding and modify page, check it can show the right error message
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])

    def test_interfacelabels_validation_add_modify(self):
        self.step.genStep("add a invalid data in inputbox labels, check the error message")
        self.name = genRandomChar(str_type = "spec_char",length=6)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.name)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        
        assert_true(self.lb.be.text(ui_name=self.lb.el['text add_errormsg']).is_displayed())
        self.lb.be.icon(attr=self.lb.el['icon msgclose'],section=self.lb.be.icon(attr=self.lb.el['icon glo_msg']).xpath).click(2)
        
        self.step.genStep("add a new label")
        self.ch_name = genRandomChar(str_type = "spec_char",length=10)
        self.addname = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(3)
        
        self.step.genStep("modify this label")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.lb_tb.set(row =self.addname,value ={self.lb.el['table label']:self.ch_name})
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        assert_true(self.lb.be.text(ui_name=self.lb.el['text save_errormsg']).is_displayed())
        
        self.lb.be.icon(attr=self.lb.el['icon msgclose'],section=self.lb.be.icon(attr=self.lb.el['icon glo_msg']).xpath).click(2)
        self.lb.lb_tb.set(row =self.ch_name,value ={self.lb.el['table label']:self.addname})
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)

        self.step.genStep("add a new label whose name is the same with the first")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][1])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        assert_true(self.lb.be.text(ui_name=self.lb.el['text same_errmsg']).is_displayed())
        self.lb.be.icon(attr=self.lb.el['icon msgclose'],section=self.lb.be.icon(attr=self.lb.el['icon glo_msg']).xpath).click(2)
        self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)

        self.step.genStep("reopen the page")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
        self.step.genStep("add a new label , type as 'lan',but  name is the same with the first created label")
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.drive_data['typename'][0])
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).set(self.addname)
        self.lb.be.button(ui_name=self.lb.el['button def_add']).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save']).click(2)
        
        self.step.genStep("compare with restapi and ui, make sure it is the same")
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        ui_data = self.lb.lb_tb.data(columns=[self.lb.el['table type'],self.lb.el['table label']],included = True)
        self.lb.be.button(ui_name=self.lb.el['button ui_close'],section=self.lb.be.icon(attr=self.lb.be.el['common_element']['icon btn_set'],ignore_hidden=True).xpath).click(2)
        rest_data = getGmsRestSession(GmsRestURL.GMS_INTERFACELABELS)
        rest_api_data = self.lb.parseRest(rest_data)
        assert_true([self.drive_data['typename'][0],self.addname] in rest_api_data)
        assert_true([self.drive_data['typename'][1],self.addname] in rest_api_data)
        self.step.genInfo('UI data: %s, Rest data: %s.' % (ui_data,rest_api_data))
        assert_true(assertRecordsEqual(ui_data,rest_api_data))
        
    def tearDown(self):
        try:
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            self.lb.lb_tb.delete(row = self.addname)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(1)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
            self.lb.lb_tb.delete(row = self.addname)
            self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.el['text title']).click(1)
            self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.be.icon(attr=self.lb.el['icon ui_dialog'],ignore_hidden = True).xpath).click(2)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

