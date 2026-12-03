import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.currentflows,
    pytest.mark.currentflowsTC_02
]
class TestCurrentFlowsCustomizeTitle(unittest.TestCase):
    """
    Verify the options availble for Customize button.
    author:wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_currentFlowsCustomizeTitle(self):
        cf = CurrentFlows()
        time.sleep(3)
        self.step.genStep("Click the 'Customize' button.")
        el_section = cf.be.icon(attr=cf.el['icon el_section']).xpath
        cf.be.button(ui_name=cf.el['button def_customize'], section=el_section).click(1)
        
        self.step.genStep("Select all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox customize_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(True)
        cf.be.button(ui_name=cf.el['button ok'], ignore_hidden=True).click(1)
        
        self.step.genStep("Verify that the selected options are in the table header.")
        table_header = cf.tb.header
        for header in list(cf.be.dict_filter(cf.el,['checkbox customize_']).values()):
            self.step.genInfo("Verify that '%s' column is in the table header." % header)
            assert_true(header in table_header)
        
        self.step.genStep("Click the 'Customize' button.")
        cf.be.button(ui_name=cf.el['button def_customize'], section=el_section).click(1)
        
        self.step.genStep("Disselect all options in 'Customize Current Flows Table' dialog.")
        for key,val in cf.be.dict_filter(cf.el,['checkbox customize_']).items():
            cf.be.auto_detect(element_type=key, ui_name=val, section=cf.el['section custom_table']).set(False)
        cf.be.button(ui_name=cf.el['button ok'], ignore_hidden=True).click(1)
        
        self.step.genStep("Verify that the disselected options are not in the table header.")
        table_header = cf.tb.header
        for header in list(cf.be.dict_filter(cf.el,['checkbox customize_']).values()):
            self.step.genInfo("Verify that '%s' column is not in the table header." % header)
            assert_false(header in table_header)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit() 
