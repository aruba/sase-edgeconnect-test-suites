import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.flowstab,
    pytest.mark.test_flows_customize_title
]
class TestFlowCustomizeTitle(unittest.TestCase):
    """
    Verify the options availble for Customize button.
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_flowCustomizeTitle(self):
        cf = FlowsTab()
        menu = Menu()
        menu.open(cf.menu_nav[0],cf.menu_nav[1])
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        self.step.genStep("Click the 'Customize' button.")
        cf.be.button(ui_name=cf.el['button customize']).click(1)
        
        self.step.genStep("Select all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox customize_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(True)
        cf.be.button(ui_name=cf.el['button ok'], section=cf.el['section custom_table']).click(1)
        
        self.step.genStep("Verify that the selected options are in the table header.")
        table_header = cf.tb.header
        self.step.genInfo("get the table header infor '%s' " % table_header)
        for header in list(cf.be.dict_filter(cf.el,['checkbox customize_']).values()):
            self.step.genInfo("Verify that '%s' column is in the table header." % header)
            assert_true(header in table_header)
        
        self.step.genStep("Click the 'Customize' button.")
        cf.be.button(ui_name=cf.el['button customize']).click(1)
        
        self.step.genStep("Disselect all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox customize_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(False)
        cf.be.button(ui_name=cf.el['button ok'], section=cf.el['section custom_table']).click(1)
        
        self.step.genStep("Verify that the disselected options are not in the table header.")
        table_header = cf.tb.header
        for header in list(cf.be.dict_filter(cf.el,['checkbox customize_']).values()):
            self.step.genInfo("Verify that '%s' column is not in the table header." % header)
            assert_false(header in table_header)
            
        cf.be.button(ui_name=cf.el['button customize']).click(1)
        
        self.step.genStep("Select all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox inb_','checkbox oub_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(True)
        cf.be.button(ui_name=cf.el['button ok'], section=cf.el['section custom_table']).click(1)
        table_header = cf.tb.header
        inb_header = ['Inbound Reduction %','Inbound Bytes','Outbound Bytes','Outbound Reduction %']
        assert_equal(inb_header,table_header)
        
        cf.be.button(ui_name=cf.el['button customize']).click(1)
        self.step.genStep("Disselect all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox inb_','checkbox oub_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(False)
        cf.be.button(ui_name=cf.el['button ok'], section=cf.el['section custom_table']).click(1)
        
        self.step.genStep("Verify that the disselected options are not in the table header.")
        table_header = cf.tb.header
        assert_false(inb_header in table_header)
    
    def tearDown(self):
        try:
            restoreFlowsFilters()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
