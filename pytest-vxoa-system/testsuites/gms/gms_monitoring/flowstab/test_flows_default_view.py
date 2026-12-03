import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.flowsTC_01
]
class TestFlowsDefaultView(unittest.TestCase):
    """
    Verify the default view of flows tab
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
    
    def test_FlowsDefaultView(self):
        self.step.genStep("Select the Flows tab from view menu.")
        menu = Menu()
        flowstab = FlowsTab()
        tabnav = TabNav()
        menu.open(flowstab.menu_nav[0], flowstab.menu_nav[1])
        
        self.step.genStep('Verify default elements are displayed.')
        elements = list(flowstab.be.dict_filter(flowstab.el,'def_').items())
        elements.remove(('button def_refresh', flowstab.el['button def_refresh']))
        for key,val in elements:
            self.step.genInfo('Verify "%s" is displayed.' % val)
            assert_true(flowstab.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        self.step.genStep('Verify buttons "All", "Total", "Active" are selected.')
        assert_true(flowstab.be.el['common_element']['icon active_status'] in flowstab.be.button(ui_name=flowstab.el['button def_all']).attr_class)
        assert_true(flowstab.be.el['common_element']['icon active_status'] in flowstab.be.button(ui_name=flowstab.el['button def_total']).attr_class)
        assert_true(flowstab.be.el['common_element']['icon active_status'] in flowstab.be.button(ui_name=flowstab.el['button def_active']).attr_class)
        self.step.genStep('Verify default buttons are enabled.')
        elements = list(flowstab.be.dict_filter(flowstab.el,'button def_').items())
        elements.remove(('button def_refresh', flowstab.el['button def_refresh']))
        for key,val in elements:
            self.step.genInfo('Verify "%s" is displayed.' % val)
            assert_true(flowstab.be.auto_detect(element_type=key, ui_name=val).is_enabled())
        
        self.step.genStep('Select appliances.')
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
        self.step.genStep('Verify elements and table are displayed.')
        for key,val in list(flowstab.be.dict_filter(flowstab.el, ['button def_refresh', 'link reset_flows', 'link rcfy_flow', 'button customize', 'button export']).items()):
            self.step.genInfo('Verify "%s" is displayed.' % val)
            assert_true(flowstab.be.auto_detect(element_type=key, ui_name=val).is_displayed())
        
        self.step.genStep("Verify table header is correct.")
        exp_hdr = list(flowstab.be.dict_filter(flowstab.el, ['table ']).values())
        act_hdr = [x for x in flowstab.tb.header if x]
        self.step.genInfo("Expected: %s, actual: %s" % (exp_hdr,act_hdr))
        assert_equal(sorted(exp_hdr),sorted(act_hdr))
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
