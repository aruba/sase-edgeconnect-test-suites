import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.ipsec_pre_shared_key_rotation,
    pytest.mark.test_IpsecPresharedKeyRotationtab_default_view,
    pytest.mark.sanity_test
]
class TestIpsecPresharedKeyRotationtabDefaultView(unittest.TestCase):
    """
    Verify Ipsec Preshared KeyRotationtab default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = IpsecPresharedKeyRotationtab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_IpsecPresharedKeyRotationtabDefaultView(self):
        self.step.genStep("verify the title, checkbox, textarea,button is displayed")
        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.report.el['text title'])

        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).is_displayed())
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox enable']).is_enabled())
        
        assert_true(self.report.be.textarea(ui_name=self.report.el['textarea period']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button save']).is_displayed())
        assert_false(self.report.be.button(ui_name=self.report.el['button save']).is_enabled())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button cancel']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button cancel']).is_enabled())
    
        self.step.genStep("click edit link to open the schedule page")
        self.report.be.link(ui_name=self.report.el['link edit'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).click(1)
        dlg = self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=2).xpath

        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],comment='Title',ignore_hidden=True,attr_partial=False,section=dlg).text, self.report.el['text def_title'])
        
        self.step.genStep("click daily,weekly,monthly,yearly button step by step and check the status, elements")
        
        for key, btn_name in list(self.report.be.dict_filter(self.report.el, ['button wi_']).items()):
            self.step.genStep("Switch to '%s' view." % btn_name)
            btn = self.report.be.button(ui_name=btn_name, section=dlg)
            btn.click(1)
            self.step.genInfo("Verify '%s' button is clicked." % btn_name)
            assert_true(self.report.be.el['common_element']['icon active_status'] in btn.attr_class)
            self.step.genInfo("Verify all recurrence buttons are shown.")
            for btn_name in list(self.report.be.dict_filter(self.report.el, ['button wi_']).values()):
                assert_true(self.report.be.button(ui_name=btn_name, section=dlg).is_displayed())
            self.step.genInfo("Verify time widgets are displayed.")
            assert_true(self.report.be.select(ui_name=self.report.el['select widget_hour'], section=dlg).is_displayed())
            assert_true(self.report.be.select(ui_name=self.report.el['select widget_minute'], num=2, section=dlg).is_displayed())
            assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox widget_starting_on'], section=dlg).is_displayed())
            self.step.genInfo("Verify buttons OK and Cancel are shown.")
            assert_true(self.report.be.button(ui_name=self.report.el['button ok'], section=dlg).is_displayed())
            assert_true(self.report.be.button(ui_name=self.report.el['button cancel'], section=dlg).is_displayed())
            self.step.genInfo("Verify the elements on this view are shown.")
            if key == 'button wi_daily':
                for k,item in list(self.report.be.dict_filter(self.report.el, ['widget_daily']).items()):
                    assert_true(self.report.be.auto_detect(element_type=k, ui_name=item, section=dlg).is_displayed())
            elif key == 'button wi_weekly':
                for k,item in list(self.report.be.dict_filter(self.report.el, ['widget_weekly']).items()):
                    assert_true(self.report.be.auto_detect(element_type=k, ui_name=item, section=dlg).is_displayed())
            elif key == 'button wi_monthly':
                for item in list(self.report.be.dict_filter(self.report.el, ['widget_monthly']).values()):
                    assert_true(self.report.be.icon(attr=item, section=dlg).is_displayed())
            elif key == 'button wi_yearly':
                for item in list(self.report.be.dict_filter(self.report.el, ['widget_yearly']).values()):
                    assert_true(self.report.be.icon(attr=item, section=dlg).is_displayed())
        
        self.step.genStep("close the schedule page")
        self.report.be.button(ui_name=self.report.el['button cancel'], section=dlg).click(2)
        self.step.genInfo("close the schdule ipsec pre-shared key rotation page")
        self.report.be.button(ui_name=self.report.el['button cancel'], section=self.report.be.icon(attr=self.report.el['icon mi_dialog'], num=1).xpath).click(2)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()


