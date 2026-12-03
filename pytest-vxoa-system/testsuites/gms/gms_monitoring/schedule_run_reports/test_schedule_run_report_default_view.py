import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_default_view,
    pytest.mark.sanity_test
]
class TestReportDefaultView(unittest.TestCase):
    """
    Verify the default view of Report Configuration tab
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
            
    def test_reportDefaultView(self):
        self.step.genStep("Create a new report.")
        self.rct.createReport(genRandomChar('alphabet', 8))
        
        self.step.genStep('Verify default elements are displayed.')
        el_section = self.rct.be.icon(attr=self.rct.el['icon el_section']).xpath
        for key, val in list(self.rct.be.dict_filter(self.rct.el, [' def_']).items()):
            self.step.genInfo('Verify "%s: %s" is displayed.' % (key, val))
            assert_true(self.rct.be.auto_detect(element_type=key, ui_name=val, section=el_section).is_displayed())
        
        self.step.genStep('Verify Appliance Box, Top selector, Traffic Type selector are displayed.')
        assert_true(self.rct.be.icon(attr=self.rct.el['icon app_box']).is_displayed())
        assert_true(self.rct.be.select(ui_name=self.rct.el['select top']).is_displayed())
        assert_true(self.rct.be.select(ui_name=self.rct.el['select traffic_type'], num=2).is_displayed())
        
        self.step.genStep('Verify "Dailly", "Hourly", "Minutely" checkboxes are displayed.')
        assert_true(self.rct.be.checkbox(ui_name=self.rct.el['checkbox daily'], num=1).is_displayed())
        assert_true(self.rct.be.checkbox(ui_name=self.rct.el['checkbox hourly'], num=2).is_displayed())
        assert_true(self.rct.be.checkbox(ui_name=self.rct.el['checkbox minutely'], num=3).is_displayed())
        
        self.step.genStep('Verify help content can be expanded and collapsed correctly.')
        common_el = self.rct.be.el['common_element']
        self.step.genInfo("Verify the help link(%s) is displayed." % common_el['text help'])
        assert_true(self.rct.be.text(ui_name=common_el['text help'],comment='Help link').is_displayed())
        self.step.genInfo("Click the help link, and check the help content is displayed.")
        self.rct.be.text(ui_name=common_el['text help'],comment='Help link').click()
        assert_true(self.rct.be.icon(attr=common_el['icon help_content'],comment='Help content').is_displayed())
        self.step.genInfo("Click the help link, and check the help content is disappeared.")
        self.rct.be.text(ui_name=common_el['text help'],comment='Help link').click()
        assert_false(self.rct.be.icon(attr=common_el['icon help_content'],comment='Help content').is_displayed())
        
        self.step.genStep("Click Edit link to open the Schedule Widget.")
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        dlg = self.rct.be.icon(attr=self.rct.el['icon widget'], ignore_hidden=True).xpath
        for key, btn_name in list(self.rct.be.dict_filter(self.rct.el, ['button wi_']).items()):
            self.step.genStep("Switch to '%s' view." % btn_name)
            btn = self.rct.be.button(ui_name=btn_name, section=dlg)
            btn.click(1)
            self.step.genInfo("Verify '%s' button is clicked." % btn_name)
            assert_true(self.rct.be.el['common_element']['icon active_status'] in btn.attr_class)
            self.step.genInfo("Verify all recurrence buttons are shown.")
            for btn_name in list(self.rct.be.dict_filter(self.rct.el, ['button wi_']).values()):
                assert_true(self.rct.be.button(ui_name=btn_name, section=dlg).is_displayed())
            self.step.genInfo("Verify time widgets are displayed.")
            assert_true(self.rct.be.select(ui_name=self.rct.el['select widget_hour'], section=dlg).is_displayed())
            assert_true(self.rct.be.select(ui_name=self.rct.el['select widget_minute'], num=2, section=dlg).is_displayed())
            assert_true(self.rct.be.inputbox(ui_name=self.rct.el['inputbox widget_starting_on'], section=dlg).is_displayed())
            self.step.genInfo("Verify buttons OK and Cancel are shown.")
            assert_true(self.rct.be.button(ui_name=self.rct.el['button ok'], section=dlg).is_displayed())
            assert_true(self.rct.be.button(ui_name=self.rct.el['button cancel'], section=dlg).is_displayed())
            self.step.genInfo("Verify the elements on this view are shown.")
            if key == 'button wi_daily':
                for k,item in list(self.rct.be.dict_filter(self.rct.el, ['widget_daily']).items()):
                    assert_true(self.rct.be.auto_detect(element_type=k, ui_name=item, section=dlg).is_displayed())
            elif key == 'button wi_weekly':
                for k,item in list(self.rct.be.dict_filter(self.rct.el, ['widget_weekly']).items()):
                    assert_true(self.rct.be.auto_detect(element_type=k, ui_name=item, section=dlg).is_displayed())
            elif key == 'button wi_monthly':
                for item in list(self.rct.be.dict_filter(self.rct.el, ['widget_monthly']).values()):
                    assert_true(self.rct.be.icon(attr=item, section=dlg).is_displayed())
            elif key == 'button wi_yearly':
                for item in list(self.rct.be.dict_filter(self.rct.el, ['widget_yearly']).values()):
                    assert_true(self.rct.be.icon(attr=item, section=dlg).is_displayed())
        self.step.genStep("Close the Schedule Widget.")
        self.rct.be.button(ui_name=self.rct.el['button cancel'], section=dlg).click(2)
        
    def tearDown(self):
        try:
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
