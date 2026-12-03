import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.interface_labels,
    pytest.mark.test_InterfaceLabels_default_view,
    pytest.mark.sanity_test
]
class TestInterfaceLabelsDefaultView(unittest.TestCase):
    """
    Verify Interface Labels default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()      
        self.lb = InterfaceLabels()
        self.menu.open(self.lb.menu_nav[0],self.lb.menu_nav[1])
        
    def test_interfacelabels_DefaultView(self):
        self.step.genStep("verify the title,inputbox and select is displayed ")
        assert_equal(self.lb.be.icon(attr=self.lb.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.lb.el['text title'])

        assert_true(self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).is_displayed())
        assert_true(assertRecordsEqual(sorted(self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).options), sorted(self.drive_data["typename"])))
        assert_true(self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog'])).is_displayed())
        
        self.step.genStep("Verify the {0} table header is correct.".format(self.lb.el['text title']))
        exp_hdr = list(self.lb.be.dict_filter(self.lb.el, ['table ']).values())
        act_hdr = [x for x in self.lb.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))

        self.step.genStep("verify the button status")
        assert_true(self.lb.be.button(ui_name=self.lb.el['button def_add']).is_displayed())
        assert_false(self.lb.be.button(ui_name=self.lb.el['button def_add']).is_enabled())
        
        assert_true(self.lb.be.button(ui_name=self.lb.el['button def_save']).is_displayed())
        assert_false(self.lb.be.button(ui_name=self.lb.el['button def_save']).is_enabled())
    
        assert_true(self.lb.be.button(ui_name=self.lb.el['button ui_close']).is_displayed())
        assert_true(self.lb.be.button(ui_name=self.lb.el['button ui_close']).is_enabled())
        
    def tearDown(self):
        try:
            self.lb.be.button(ui_name=self.lb.el['button ui_close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

